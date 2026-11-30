#!/usr/bin/env python3
"""Prepare and run one integral release through the existing bounded gateway.

No model fits. Preparation is local; the isolated Linux rehearsal is explicit.
Installing gateway code requires the visible standard macOS Terminal window.
A legacy upload needs room for staging and sealing before sending the archive.
After a successful legacy apply the client can remove that exact inbox archive
when its checksum still matches a verified T7 copy and the active release.
"""
import argparse,gzip,importlib.util,io,json,os,re,secrets,shlex,subprocess,sys,tarfile
from pathlib import Path
sys.path.insert(0,str(Path.home()/'Documents/GitHub/VWG_Project/scripts'))
from trial_storage import checked_tree
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('core',ROOT/'deploy/integral_release.py');core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core)

def run(args,**kw):return subprocess.run([str(x) for x in args],check=True,**kw)
def git(root,*args):return subprocess.check_output(['git','-C',str(root),*args],text=True).strip()
def check_checkout(root):
 if git(root,'branch','--show-current')!='main' or git(root,'status','--porcelain') or git(root,'rev-parse','HEAD')!=git(root,'rev-parse','origin/main'):raise ValueError('Alleen schone actuele main: '+str(root))
 return git(root,'rev-parse','HEAD')

def prepare(recipe_file,baseline,output,project):
 recipe=json.loads(recipe_file.read_text());analysis=Path(recipe['analysis_root']);website=Path(recipe['website_root'])
 if recipe.get('dashboard_trim_root') or recipe.get('dashboard_trim_evidence'):
  checked_tree(recipe['dashboard_trim_root'])
  checked_tree(recipe['dashboard_trim_evidence'])
  checked_tree(output)
 trial=recipe['mode']=='local_rehearsal'
 if trial:output=checked_tree(output)
 commits={name:check_checkout(path) for name,path in [('Meijendel',analysis),('VWG_M',website),('VWG_Project',project)]}
 if output.exists():raise ValueError('Nieuw uitvoerpad vereist')
 output.mkdir(parents=True,mode=0o700)
 if trial and (baseline is None or recipe['year_to']>2025):raise ValueError('Historische Linux-proef vraagt de bewaarde basisbeoordeling tot2025')
 recipe=recipe|dict(local_probe=False,cms_migrations=[],release_id='candidate-'+commits['Meijendel'][:12]) if trial else recipe
 if not trial:
  run(['bash',analysis/'scripts/validate_meijendel_export.sh',recipe['sql'],recipe['sql_manifest']])
 manifest=core.build_package(recipe,output/'payload')
 receipt=dict(schema='meijendel-integral-gateway-v1',intent='isolated_trial' if trial else 'production',commits=commits,source_hash=manifest['source_hash'],year_to=manifest['year_to'],canonical_export_validated=not trial)
 core.atomic_json(output/'receipt.json',receipt)
 archive=output/'payload.tar.gz'
 with tarfile.open(archive,'w:gz',compresslevel=1) as tar:
  tar.add(output/'payload',arcname='payload');tar.add(output/'receipt.json',arcname='receipt.json')
  if trial:tar.add(baseline,arcname='baseline-bootstrap')
 prepared=dict(schema='meijendel-integral-prepared-v1',commits=commits,recipe=recipe,project_root=str(project),archive=str(archive),sha256=core.sha(archive),intent=receipt['intent'])
 core.atomic_json(output/'prepared.json',prepared)
 print('PREPARED='+str(output/'prepared.json'),flush=True)
 return output/'prepared.json'

def prepare_presentation(previous_file,base_file,output,project):
 previous=json.loads(previous_file.read_text())
 output=checked_tree(output)
 receiptdir=previous_file.parent
 recipe=previous['recipe']
 analysis=Path(recipe['analysis_root']);website=Path(recipe['website_root'])
 roots={'Meijendel':analysis,'VWG_M':website,'VWG_Project':project}
 commits={name:check_checkout(root) for name,root in roots.items()}
 # The validated input may precede a change to deployment tooling only.
 tooling={'deploy/integral_gateway_client.py','deploy/integral_release_linux.py',
          'tests/test_integral_linux.py','tests/test_integral_gateway_client.py','deploy/README_DEPLOY.md'}
 for name,root in roots.items():
  before=previous['commits'][name]
  run(['git','-C',root,'merge-base','--is-ancestor',before,commits[name]])
  paths=set(git(root,'diff','--name-only',before,commits[name]).splitlines())
  if name=='VWG_M' and paths or name=='Meijendel' and paths-tooling:
   raise ValueError('Kandidaatbestanden komen niet overeen met main: '+name)
 spec=importlib.util.spec_from_file_location('linux',analysis/'deploy/integral_release_linux.py')
 linux=importlib.util.module_from_spec(spec);spec.loader.exec_module(linux)
 payload=receiptdir/'payload'
 release=core.verify(payload)
 base_bytes=base_file.read_bytes();base=json.loads(base_bytes)
 if recipe.get('dashboard_trim_evidence'):
  proof=json.loads(Path(recipe['dashboard_trim_evidence']).read_text())
  if proof['actieve_release']!=base['release_id'] or proof['productiecommits']!=base['source_commits']:
   raise ValueError('Dashboard is getoetst tegen een andere actieve basisrelease')
 base_commits={name:base['source_commits'][name] for name in ('Meijendel','VWG_M')}
 for name,start in base_commits.items():run(['git','-C',roots[name],'merge-base','--is-ancestor',start,commits[name]])
 changes=linux.presentation_changes(base,release)
 receipt=json.loads((receiptdir/'receipt.json').read_text())
 if receipt['commits']!=previous['commits']:raise ValueError('Kandidaatbewijs en broncommits wijken af')
 receipt=receipt|{'commits':commits}
 linux.verify_production_intent(receipt,release)
 meta=dict(schema=linux.PRESENTATION_SCHEMA,base_release=base['release_id'],
           base_manifest_sha256=core.sha(base_file),base_commits=base_commits,
           changed_files=changes,receipt=receipt,release=release)
 content=(json.dumps(meta,sort_keys=True)+'\n').encode()
 changed_paths=[core.safe_path(payload,name) for name,digest in sorted(changes.items()) if digest is not None]
 if len(changed_paths)>=256 or len(content)+sum(path.stat().st_size for path in changed_paths)>linux.PRESENTATION_LIMIT:
  raise ValueError('Presentatiepakket overschrijdt de gatewaygrens')
 output.mkdir(mode=0o700)
 archive=output/'payload.tar.gz'
 with archive.open('xb') as handle,gzip.GzipFile(fileobj=handle,mode='wb',filename='',mtime=0) as gzip_stream:
  with tarfile.open(fileobj=gzip_stream,mode='w') as tar:
   member=tarfile.TarInfo('presentation.json');member.size=len(content);tar.addfile(member,io.BytesIO(content))
   for name,digest in sorted(changes.items()):
    if digest is not None:tar.add(core.safe_path(payload,name),arcname='delta/'+name,recursive=False)
 if archive.stat().st_size>linux.PRESENTATION_LIMIT:raise ValueError('Gecomprimeerd pakket overschrijdt de gatewaygrens')
 prepared=dict(schema='meijendel-integral-prepared-v1',commits=commits,recipe=recipe,project_root=str(project),
               archive=str(archive),sha256=core.sha(archive),intent='production',presentation_base=base_commits)
 core.atomic_json(output/'prepared.json',prepared)
 print(f"Presentatiepakket: {len(changes)} wijzigingen, {archive.stat().st_size} bytes, SHA-256 {prepared['sha256']}")


def prepare_component(archive,base_file,output,project):
 archive=checked_tree(archive)
 output=checked_tree(output)
 if archive.stat().st_size>PRESENTATION_LIMIT+1024**2:
  raise ValueError('Websitecomponent overschrijdt de omvanggrens')
 with tarfile.open(archive,'r:') as bundle:
  member=bundle.next()
  if member is None or member.name!='website-component.json' or not member.isfile() or member.size>1024**2:
   raise ValueError('Geen websitecomponentmanifest')
  with bundle.extractfile(member) as stream:plan=json.load(stream)
 base=json.loads(base_file.read_bytes())
 base_commits={name:base['source_commits'][name] for name in ('Meijendel','VWG_M')}
 if (plan['schema']!='vwgm-website-component-plan-v1' or plan['production_commits']!=base_commits
     or plan['base_manifest_sha256']!=core.sha(base_file) or plan['base_release']!=base['release_id']):
  raise ValueError('Websitecomponent heeft een andere releasebasis')
 commits=base['source_commits']|{'VWG_M':plan['candidate_vwg_m_commit']}
 if any(not re.fullmatch('[a-f0-9]{40}',value) for value in commits.values()):
  raise ValueError('Websitecomponent vereist exacte broncommits')
 output.mkdir(mode=0o700)
 prepared=dict(schema='meijendel-integral-prepared-v1',commits=commits,
               recipe=dict(analysis_root=str(project.parent/'Meijendel'),website_root=str(project.parent/'VWG_M')),
               project_root=str(project),archive=str(archive),sha256=core.sha(archive),
               intent='production',website_component=True,component_base=base_commits)
 path=output/'prepared.json'
 core.atomic_json(path,prepared)
 print('PREPARED='+str(path),flush=True)
 return path


def check_component_sources(prepared,repos):
 for name,root in repos.items():
  commit=prepared['commits'][name]
  if not re.fullmatch('[a-f0-9]{40}',commit):
   raise ValueError('Websitecomponent vereist exacte broncommits')
  run(['git','-C',root,'merge-base','--is-ancestor',commit,'refs/remotes/origin/main'])
 run(['git','-C',repos['VWG_M'],'merge-base','--is-ancestor',
      prepared['component_base']['VWG_M'],prepared['commits']['VWG_M']])


def check_preflight_commits(response,prepared,repos):
 if response.get('stage')!='preflight' or response.get('commits')!=prepared['commits']:
  raise ValueError('Preflight hoort niet bij de voorbereide release')
 previous=response.get('production_commits',{})
 if set(previous)!={'Meijendel','VWG_M'}:
  raise ValueError('Preflight mist de geregistreerde componentcommits')
 for name,old in previous.items():
  if not isinstance(old,str) or not re.fullmatch('[0-9a-f]{40}',old):
   raise ValueError('Ongeldige productiecommit: '+name)
  run(['git','-C',repos[name],'merge-base','--is-ancestor',old,prepared['commits'][name]])


GIB=1024**3
PRESENTATION_LIMIT=32*1024**2

# Match the gateway's extraction reserve, including a further compressed copy
# made while sealing a legacy inbox upload.
def package_workspace(expanded,sql_size,*,presentation=False):
 if presentation:return expanded+GIB
 return max(28*GIB,core.integral_workspace_bytes(expanded,sql_size))


def archive_workspace(archive):
 expanded=0
 sql=[]
 with tarfile.open(archive,'r|gz') as bundle:
  for count,member in enumerate(bundle,1):
   if count==1:presentation=member.name=='presentation.json'
   if count>100000 or not (member.isfile() or member.isdir()) or member.size<0:
    raise ValueError('Ongeldig releasearchief voor de opslagcontrole')
   expanded+=member.size
   if expanded>16*GIB:raise ValueError('Archief groter dan releasegrens')
   if member.name in ('payload/'+core.SQL_SOURCE,'payload/'+core.LEGACY_SQL_SOURCE):
    if not member.isfile():raise ValueError('Ongeldige SQL-export in releasearchief')
    sql.append(member.size)
 if not expanded:raise ValueError('Leeg releasearchief')
 if presentation:
  if sql or expanded>PRESENTATION_LIMIT or archive.stat().st_size>PRESENTATION_LIMIT:
   raise ValueError('Ongeldig presentatiearchief voor de opslagcontrole')
  return package_workspace(expanded,0,presentation=True)
 if len(sql)!=1 or not sql[0]:raise ValueError('Exact één SQL-export vereist')
 return package_workspace(expanded,sql[0])


def legacy_ssh(target,key):
 return ['/usr/bin/ssh','-T','-o','BatchMode=yes','-o','IdentitiesOnly=yes',
         '-o','StrictHostKeyChecking=yes','-o','ConnectTimeout=10','-i',str(key),'--',target]


def read_legacy_capacity(target,key):
 command="""import json,os
paths={'inbox':'/srv/vwgm/deploy-state/integral-inbox','packages':'/var/lib/vwgm-integral/packages'}
result={}
for name,path in paths.items():
 vfs=os.statvfs(path)
 result[name]={'device':os.stat(path).st_dev,'free':vfs.f_bavail*vfs.f_frsize}
print(json.dumps(result))
"""
 response=run([*legacy_ssh(target,key),shlex.join(['/usr/bin/python3','-c',command])],
              capture_output=True,text=True)
 return json.loads(response.stdout)


def check_legacy_capacity(archive,target,key):
 size=archive.stat().st_size
 workspace=archive_workspace(archive)
 available=read_legacy_capacity(target,key)
 inbox,packages=(available[name] for name in ('inbox','packages'))
 if inbox['device']==packages['device']:
  minima=[('VPS',min(inbox['free'],packages['free']),workspace+2*size)]
 else:
  minima=[('VPS-inbox',inbox['free'],size),('VPS-releaseopslag',packages['free'],workspace+size)]
 for label,free,needed in minima:
  print(f'OPSLAG|{label}|vrij_bytes={free}|vereist_bytes={needed}',flush=True)
  if free<needed:
   raise ValueError(f'Onvoldoende vrije ruimte voor overdracht: {label} heeft {free/GIB:.2f} GiB vrij, vereist {needed/GIB:.2f} GiB')


LEGACY_CLEANUP_PROGRAM="""import hashlib,json,os,re,stat,sys
from pathlib import Path

def remove_completed(state,production,commits,digest,size):
    if set(commits)!={'Meijendel','VWG_M','VWG_Project'} or any(
        not re.fullmatch(r'[0-9a-f]{40}',value) for value in commits.values()
    ) or not re.fullmatch(r'[0-9a-f]{64}',digest) or size<=0:
        raise ValueError('Onvolledige overdrachtsidentiteit')
    lock=state/'production.lock'
    lock.mkdir(mode=0o700)
    try:
        active=(production/'current').resolve(strict=True)
        if active.parent!=(production/'releases').resolve(strict=True):
            raise ValueError('Actieve release ligt buiten de beheerde releasemap')
        manifest=active/'release.json'
        if not stat.S_ISREG(manifest.lstat().st_mode) or manifest.stat().st_uid!=production.stat().st_uid:
            raise ValueError('Geen beheerd releasemanifest')
        live=json.loads(manifest.read_text())
        if live.get('release_id')!=active.name or live.get('source_commits')!=commits or live.get('gateway_package_sha256')!=digest:
            raise ValueError('Actieve release hoort bij een andere overdracht')
        for name in ('Meijendel','VWG_M'):
            if (state/(name+'.commit')).read_text().strip()!=commits[name]:
                raise ValueError('Geregistreerde productiecommit wijkt af')
        inbox=state/'integral-inbox'
        if inbox.is_symlink() or not inbox.is_dir():
            raise ValueError('Inboxpad wijkt af')
        archive=inbox/(commits['Meijendel']+'.tar.gz')
        try:
            fd=os.open(archive,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
        except FileNotFoundError:
            return False
        with os.fdopen(fd,'rb') as data:
            before=os.fstat(data.fileno())
            if not stat.S_ISREG(before.st_mode) or before.st_uid!=os.geteuid() or before.st_size!=size:
                raise ValueError('Geen regulier overdrachtsbestand met de verwachte eigenaar en omvang')
            if hashlib.file_digest(data,'sha256').hexdigest()!=digest:
                raise ValueError('SHA-256 van de VPS-overdracht wijkt af')
            def identity(info):
                return info.st_dev,info.st_ino,info.st_size,info.st_mtime_ns,info.st_ctime_ns
            if identity(before)!=identity(archive.lstat()):
                raise ValueError('Overdrachtsbestand veranderde tijdens controle')
            archive.unlink()
        return True
    finally:
        lock.rmdir()

if __name__=='__main__':
    if os.path.lexists('/etc/vwgm/vps-queue-required'):
        raise ValueError('Wachtrijbeleid gebruikt geen klassieke overdracht')
    removed=remove_completed(Path('/srv/vwgm/deploy-state'),
        Path('/var/lib/vwgm-integral/production'),json.loads(sys.argv[1]),sys.argv[2],int(sys.argv[3]))
    print('OVERDRACHTSARCHIEF_VERWIJDERD' if removed else 'OVERDRACHTSARCHIEF_AFWEZIG')
"""


def cleanup_legacy_inbox(prepared,target,key):
 archive=Path(prepared['archive'])
 if archive.is_symlink():raise ValueError('T7-archief is een symbolische koppeling')
 archive=checked_tree(archive)
 if not archive.is_file() or core.sha(archive)!=prepared['sha256']:
  raise ValueError('SHA-256 van het geverifieerde T7-archief wijkt af')
 command=shlex.join(['/usr/bin/python3','-I','-c',LEGACY_CLEANUP_PROGRAM,
                     json.dumps(prepared['commits']),prepared['sha256'],str(archive.stat().st_size)])
 run([*legacy_ssh(target,key),command],stdin=subprocess.DEVNULL)


def managed_execute(prepared,stage,target,key,out,repos):
 commit=prepared['commits']['Meijendel'];digest=prepared['sha256']
 archive=Path(prepared['archive']);size=archive.stat().st_size
 ssh=['/usr/bin/ssh','-T','-o','BatchMode=yes','-o','IdentitiesOnly=yes',
      '-o','StrictHostKeyChecking=yes','-i',key,'--',target]
 evidence=out/'managed-preflight.json'
 if stage=='receive':
  with archive.open('rb') as source:
   entry='vwg-m-component-receive' if prepared.get('website_component') else 'meijendel-receive'
   command=f'{entry} {commit} {digest} {size}'
   result=run([*ssh,command],stdin=source,stdout=subprocess.PIPE,text=True)
  response=json.loads(result.stdout)
 else:
  if not evidence.is_file():raise ValueError('Ontvang eerst het pakket via --stage receive')
  response=json.loads(evidence.read_text())
 if response.get('archive_sha256')!=digest or response.get('archive_bytes')!=size:
  raise ValueError('Preflight hoort niet bij dit archief')
 check_preflight_commits(response,prepared,repos)
 if stage=='receive':
  core.atomic_json(evidence,response)
  print('MEIJENDEL_PAKKET_VERZEGELD='+digest,flush=True)
 else:
  entry='vwg-m-component-apply' if prepared.get('website_component') else 'meijendel-apply'
  run([*ssh,f'{entry} {commit} {digest}'],stdin=subprocess.DEVNULL)


def managed_finalization(prepared,stage,target,key):
 commit=prepared['commits']['Meijendel'];digest=prepared['sha256']
 if stage not in ('finalize','adopt-finalization'):raise ValueError('Onbekende finalisatiefase')
 ssh=['/usr/bin/ssh','-T','-o','BatchMode=yes','-o','IdentitiesOnly=yes',
      '-o','StrictHostKeyChecking=yes','-i',key,'--',target]
 if stage=='finalize':
  run([*ssh,f'meijendel-finalize-plan {commit} {digest}'],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,text=True)
  action='meijendel-finalize'
 else:action='meijendel-adopt-finalization'
 return run([*ssh,f'{action} {commit} {digest}'],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,text=True)


def execute(prepared_file,stage,install=False,yes=False):
 p=json.loads(prepared_file.read_text());analysis=Path(p['recipe']['analysis_root']);website=Path(p['recipe']['website_root']);project=Path(p['project_root']);out=prepared_file.parent
 key=Path.home()/'.ssh/vwgm_spectraip_ed25519';target='ton@45.87.43.90'
 if stage=='cleanup-inbox':
  if p.get('website_component'):raise ValueError('Websitecomponenten gebruiken geen oudere uploadmap')
  if p['intent']!='production' or not yes:raise ValueError('Inboxopruiming vraagt een productiepak en --yes')
  return cleanup_legacy_inbox(p,target,key)
 if p['intent']=='isolated_trial':out=checked_tree(out)
 repos={'Meijendel':analysis,'VWG_M':website,'VWG_Project':project}
 if p.get('website_component'):
  if install or stage not in ('receive','apply','finalize','adopt-finalization') or not (
      os.getenv('VWG_MANAGED_DEPLOY_TARGET') and os.getenv('VWG_MANAGED_DEPLOY_SSH_KEY')):
   raise ValueError('Websitecomponenten gaan uitsluitend via de beheerde wachtrij')
  check_component_sources(p,repos)
 else:
  for name,path in repos.items():
   if check_checkout(path)!=p['commits'][name]:raise ValueError('Broncommit veranderd sinds pakketbouw: '+name)
 if core.sha(p['archive'])!=p['sha256']:raise ValueError('Lokaal pakket gewijzigd')
 if stage in ('apply','rollback') and (p['intent']!='production' or not yes):raise ValueError('Productieactie vraagt een productiepak en --yes')
 managed_target=os.getenv('VWG_MANAGED_DEPLOY_TARGET','')
 managed_key=os.getenv('VWG_MANAGED_DEPLOY_SSH_KEY','')
 if managed_target or managed_key:
  if not managed_target or not managed_key or not Path(managed_key).is_file():
   raise ValueError('Gebruik tegelijk de afgeschermde doelhost en deploysleutel')
  if stage not in ('receive','apply','finalize','adopt-finalization') or install or p['intent']!='production':
   raise ValueError('De afgeschermde ingang ondersteunt alleen de vaste productie-fasen')
  if stage in ('finalize','adopt-finalization'):
   return managed_finalization(p,stage,managed_target,managed_key)
  return managed_execute(p,stage,managed_target,managed_key,out,repos)
 if stage=='receive':raise ValueError('Ontvangst vereist de afgeschermde doelhost en deploysleutel')
 if install:
  if not os.isatty(0) or os.getenv('TERM_PROGRAM')!='Apple_Terminal':raise ValueError('Start installatie zelf in het standaard macOS Terminal-venster')
  env=os.environ|dict(VWG_M_DIR=str(website),MEIJENDEL_DIR=str(analysis))
  run(['bash',project/'scripts/install_vwgm_admin_gateway_vps.sh','--apply','--yes'],env=env)
 commit=p['commits']['Meijendel'];digest=p['sha256']
 if not re.fullmatch('[0-9a-f]{40}',commit):raise ValueError('Exacte Meijendel-commit vereist')
 operations=out/'operations.json'
 saved=json.loads(operations.read_text()) if operations.exists() else {}
 if stage in ('preflight','apply','rehearse') and 'preflight' not in saved:
  check_legacy_capacity(Path(p['archive']),target,key)
  run(['/usr/bin/rsync','-a','--partial','-e',shlex.join(legacy_ssh(target,key)[:-2]),p['archive'],target+':/srv/vwgm/deploy-state/integral-inbox/'+commit+'.tar.gz'])
 def gateway(operation):
  # A reconnect reuses its saved operation ID, never starts another import.
  item=saved.get(operation);env=os.environ|dict(GATEWAY_ACTION='meijendel-integral')
  env.pop('GATEWAY_OPERATION_ID',None);env.pop('GATEWAY_NEW_OPERATION_ID',None)
  if item and item['state']=='complete':return (out/(operation+'.log')).read_text()
  if item and item['state']=='failed':raise RuntimeError('Vorige fase is definitief mislukt; beoordeel '+str(out/(operation+'.log'))+' voordat een nieuwe operatie wordt gemaakt')
  if item:env['GATEWAY_OPERATION_ID']=item['id']
  else:
   item=dict(id=secrets.token_hex(16),state='pending');saved[operation]=item;core.atomic_json(operations,saved);env['GATEWAY_NEW_OPERATION_ID']=item['id']
  print('GATEWAY_STAGE='+operation+' operation='+item['id'],flush=True)
  with (out/(operation+'.log')).open('w') as log:
   result=subprocess.run(['bash',str(analysis/'deploy/run_gateway_job_vps.sh'),operation,commit,digest],env=env,stdout=log,stderr=log)
  if result.returncode and 'GATEWAY_JOB_STATUS=' in (out/(operation+'.log')).read_text():
   item['state']='failed';core.atomic_json(operations,saved)
  if result.returncode:raise RuntimeError('Gatewayfase '+operation+' niet voltooid; log='+str(out/(operation+'.log'))+'; hervat dezelfde operatie '+item['id'])
  item['state']='complete';core.atomic_json(operations,saved);return (out/(operation+'.log')).read_text()
 if stage in ('rehearse','apply'):
  text=gateway('preflight');response=next(json.loads(line) for line in text.splitlines() if line.startswith('{') and 'production_commits' in line)
  check_preflight_commits(response,p,repos)
 text=gateway(stage)
 if stage=='rehearse':
  evidence=next(json.loads(line) for line in text.splitlines() if line.startswith('{') and 'meijendel-integral-linux-proof-v1' in line)
  if not evidence.get('success') or evidence['production_before']!=evidence['production_after']:raise ValueError('Geen groene onveranderde productie-identiteit')
  core.atomic_json(out/'linux-proof.json',evidence);gateway('cleanup')
 if stage=='apply':
  try:cleanup_legacy_inbox(p,target,key)
  except (OSError,ValueError,subprocess.SubprocessError) as error:
   print('AANDACHT: productie toegepast; overdrachtsbestand apart beoordelen: '+str(error),file=sys.stderr,flush=True)
 print('KLAAR — '+stage+' via gesloten gateway; '+('productie-inhoud niet gepubliceerd' if p['intent']=='isolated_trial' else 'controleer geregistreerde release'),flush=True)


def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--recipe',type=Path);a.add_argument('--baseline-bootstrap',type=Path);a.add_argument('--output',type=Path);a.add_argument('--project-root',type=Path);a.add_argument('--prepared',type=Path);a.add_argument('--stage',choices=['prepare','prepare-presentation','prepare-component','receive','preflight','rehearse','apply','rollback','cleanup','cleanup-inbox','finalize','adopt-finalization'],default='prepare');a.add_argument('--base-manifest',type=Path);a.add_argument('--install-gateway',action='store_true');a.add_argument('--yes',action='store_true');args=a.parse_args()
 if args.stage=='prepare-presentation':
  if not all([args.prepared,args.base_manifest,args.output,args.project_root]):a.error('prepare-presentation vraagt prepared, base-manifest, output en project-root')
  prepare_presentation(args.prepared,args.base_manifest,args.output,args.project_root)
 elif args.stage=='prepare-component':
  if not all([args.prepared,args.base_manifest,args.output,args.project_root]):a.error('prepare-component vraagt pakket, basismanifest, output en project-root')
  prepare_component(args.prepared,args.base_manifest,args.output,args.project_root)
 elif args.stage=='prepare':
  if not all([args.recipe,args.output,args.project_root]):a.error('prepare vraagt recipe, output en project-root')
  prepare(args.recipe,args.baseline_bootstrap,args.output,args.project_root)
 else:
  if not args.prepared:a.error('prepared ontbreekt')
  execute(args.prepared,args.stage,args.install_gateway,args.yes)
if __name__=='__main__':main()
