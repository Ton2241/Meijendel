#!/usr/bin/python3
"""Fixed Linux hooks for the hash-bound VWG gateway; no arbitrary commands/paths."""
from __future__ import annotations
import argparse,contextlib,gzip,hashlib,ipaddress,socket,http.server,tarfile,importlib.util,json,os,re,shutil,signal,stat,subprocess,sys,tempfile,time,urllib.parse,urllib.request
from datetime import datetime,timedelta,timezone
from html.parser import HTMLParser
from pathlib import Path
BASE=Path('/srv/vwgm');STATE=BASE/'deploy-state';CONTROL=Path('/var/lib/vwgm-integral');INSTALL=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('integral_release',INSTALL/'integral_release.py');core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core)
QUEUE_POLICY=Path('/etc/vwgm/vps-queue-required')
QUEUE_HELPER=Path('/usr/local/libexec/vwgm-admin/vps-queue.py')
QUEUE_CONFIG=Path('/etc/vwgm/vps-queue')
FINALIZATION_STATE=CONTROL/'finalization.json'
FINALIZATION_PLAN=CONTROL/'finalization-plan.json'
FINALIZATION_AUDIT=CONTROL/'finalization-audit'
CHAIN_RECEIPTS=CONTROL/'backup-chain-receipts'
PROOF_VALIDATOR=INSTALL/'backup_chain_proof.py'
SUPPORTED_SNAPSHOT_VERSIONS={('7.4.1-90080 Update 2','7.5.1-1915')}
GIB=1024**3
MAX_RECEIVE_BYTES=16*GIB
MIN_FINALIZED_FREE_BYTES=36*GIB
RECEIVE_TIMEOUT=600
OBJECTS=('vogelstand_1924','website_species_mapping','website_plot_mapping','website_species_mapping_public','website_plot_mapping_public','website_species_territoria','website_species_trends','website_plot_year_totals','website_plot_species_totals')

def root_directory(path,mode=0o751):
 path=Path(path)
 if path==CONTROL:path.mkdir(mode=mode,exist_ok=True)
 else:
  if not path.is_relative_to(CONTROL):raise ValueError('Geen beheerd rootpad')
  root_directory(path.parent);path.mkdir(mode=mode,exist_ok=True)
 value=path.lstat()
 if not stat.S_ISDIR(value.st_mode) or value.st_uid!=0 or value.st_gid!=0 or value.st_mode&0o022:raise ValueError('Onveilig beheerd pad: '+str(path))
 return path

def guard_payload(m):
 if m.get('legacy') or set(m.get('components',[]))!={'website','dashboard','shiny','mysql','cms'}:raise ValueError('Geen volledig gebruikerspakket')
 source=core.sql_source(m)
 if {core.SQL_SOURCE,core.LEGACY_SQL_SOURCE}.issubset(m.get("files",{})):raise ValueError("Twee SQL-naamsvarianten in pakket")
 if m.get('mysql')!={'source':source,'website_objects':'data/website_objects.sql','database':'Meijendel'}:raise ValueError('Onbekende SQL-binding')
 if not re.fullmatch(r'data/cache/[A-Za-z0-9_.-]+\.rds',m.get('cache',{}).get('root','')):raise ValueError('Onbekende cachebinding')
 presentations={'bootstrap':'www/outputs/bootstrap-presentatie-2026','group_index':'www/outputs/aantalsindex-preview'}
 if not any(name in m for name in presentations):raise ValueError('Geen presentatieonderdeel')
 for name,path in presentations.items():
  if name in m and m[name].get('root')!=path:raise ValueError('Onbekende presentatiebinding: '+name)
 required=[source,source+'.manifest',m['cache']['root'],str(Path(m['cache']['root']).with_suffix('.manifest')),'website/app/main.py','shiny/shiny_meijendel/app.R','www/bmp_meijendel_index.html',
           'www/bmp_meijendel_data.json','www/bmp_meijendel_data.json.manifest']
 if any(p not in m['files'] for p in required):raise ValueError('Niet gecontroleerde component')
 for relative in m.get('cms',{}).get('migrations',[]):
  if not re.fullmatch(r'sql/[0-9]{1,4}_[a-z0-9_]+\.sql',relative) or 'website/'+relative not in m['files']:raise ValueError('Niet gecontroleerde migratie')

def approved_migration(relative,digest,catalogue):
 if not re.fullmatch(r'sql/[0-9]{1,4}_[a-z0-9_]+\.sql',relative) or catalogue.get(relative)!=digest:raise ValueError('CMS-migratie niet door root goedgekeurd')

def owned_objects(names):
 if not set(OBJECTS[1:]).issubset(set(names)):raise ValueError('Productie-eigen websiteobjecten ontbreken')
 return [n for n in OBJECTS if n in names]

def sql_objects(path):
 result=set()
 with Path(path).open('rb') as source:
  for line in source:
   if line.startswith(b'INSERT '):continue
   result.update(n.decode('ascii') for n in re.findall(rb'(?:CREATE TABLE(?: IF NOT EXISTS)?|VIEW)\s+`([A-Za-z0-9_]+)`',line))
 if not result:raise ValueError('SQL-objectinventaris ontbreekt')
 return result

def layout(commit,trial=True):
 if not re.fullmatch('[0-9a-f]{40}',commit):raise ValueError('Exacte commit vereist')
 short=commit[:12]
 return dict(commit=commit,trial=trial,root=str(CONTROL/('trial/'+commit if trial else 'production')),
  database='vwg_integral_'+short if trial else 'vwg',mysql='vwgm_integral_mysql_'+short if trial else 'meijendel-mysql',
  shiny='vwgm_integral_shiny_'+short if trial else 'shiny_meijendel',network='vwgm_integral_'+short,
  units={role:'vwgm-integral-'+role+('-trial-'+short if trial else '') for role in ('website','dashboard','caddy')},
  ports=dict(mysql=33317 if trial else 3307,website=18197 if trial else 8091,dashboard=18196,shiny=18198 if trial else 3838,caddy=18199 if trial else 443))

def guard_trial_layout(m):
 expected=layout(m['commit'],True)
 if not m.get('trial') or any(m[k]!=expected[k] for k in ('root','database','mysql','shiny','network','units','ports')):raise ValueError('Proef moet volledig geïsoleerd blijven')

def caddy_config(source,trial=True,shiny_upstream=None):
 # Use the existing auth routes, never replace them with an unauthenticated file server.
 start=source.index('(vwg_app_routes) {');depth=0;end=None
 for i in range(source.index('{',start),len(source)):
  if source[i]=='{':depth+=1
  elif source[i]=='}':
   depth-=1
   if depth==0:end=i+1;break
 if end is None:raise ValueError('Onvolledige Caddy-routeconfiguratie')
 snippet=source[start:end].replace('\t\ttry_files /meijendel.sql /Meijendel.sql\n','')
 original='root * /srv/vwgm/www\n\t\tfile_server'
 if original not in snippet and '@integral_assets' not in snippet:raise ValueError('Onbekende dashboardbinding; geen automatische configuratiewijziging')
 snippet=snippet.replace(original,'reverse_proxy 127.0.0.1:18196')
 extra='''\n\t@integral_assets path /releases/* /release-config.json /bmp_meijendel_data_loader.js /groepen_grafieken/* /outputs/aantalsindex-preview/*
\thandle @integral_assets {
\t\tforward_auth 127.0.0.1:8091 {
			uri /auth/analysis-output
		}
\t\treverse_proxy 127.0.0.1:18196
\t}
'''
 if '@integral_assets' not in snippet:snippet=snippet.replace('(vwg_app_routes) {','(vwg_app_routes) {'+extra,1)
 # SQL remains behind its original member-auth handler; the selected payload changes.
 snippet=snippet.replace('root * /srv/vwgm/data\n\t\theader Content-Type "text/plain; charset=utf-8"\n\t\tfile_server','reverse_proxy 127.0.0.1:18196')
 if trial:
  snippet=snippet.replace('127.0.0.1:8091','127.0.0.1:18197').replace('127.0.0.1:3838','127.0.0.1:18198')
  if shiny_upstream is not None:
   host,port=shiny_upstream.split(':')
   if port!='3838' or not ipaddress.IPv4Address(host).is_private:raise ValueError('Geen interne Shiny-binding')
   snippet=snippet.replace('127.0.0.1:18198',shiny_upstream)
  return '{\n admin off\n persist_config off\n}\n'+snippet+'\nhttp://127.0.0.1:18199 {\n import vwg_app_routes\n}\n'
 return source[:start]+snippet+source[end:]

def run(args,**kw):return subprocess.run([str(x) for x in args],check=True,**kw)
def jsonfile(path):return json.loads(Path(path).read_text())
def secret_json(path,value):
 core.atomic_json(path,value);os.chmod(path,0o600)
def secure_file(path):
 s=Path(path).lstat()
 if not stat.S_ISREG(s.st_mode) or s.st_uid!=0 or s.st_gid!=0 or s.st_mode&0o022:raise ValueError('Geen veilig root-bestand: '+str(path))


def write_mysql_gzip(source,target):
 digest=hashlib.sha256()
 with target.open('xb') as raw:
  with gzip.GzipFile(filename='',mode='wb',fileobj=raw,compresslevel=1,mtime=0) as stream:
   for chunk in iter(lambda:source.read(1024*1024),b''):
    digest.update(chunk)
    stream.write(chunk)
  raw.flush()
  os.fsync(raw.fileno())
 return digest.hexdigest()

def mysql_backup_source(path,manifest):
 files=manifest['files']
 names={'mysql.sql','mysql.sql.gz'} & files.keys()
 if len(names)!=1:raise ValueError('Herstelset heeft geen eenduidige SQL-dump')
 name=names.pop()
 source=path/name
 if source.is_symlink() or not source.is_file() or core.sha(source)!=files[name]:
  raise ValueError('Beschadigde SQL-herstelbron')
 if name.endswith('.gz'):
  with gzip.open(source,'rb') as stream:
   if hashlib.file_digest(stream,'sha256').hexdigest()!=manifest.get('mysql_sql_sha256'):
    raise ValueError('Ongecomprimeerde SQL wijkt af van het herstelmanifest')
 return source

def sync_backup_directory(path):
 fd=os.open(path,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)

def compress_mysql_backup(path):
 manifest_path=path/'backup.json'
 manifest=jsonfile(manifest_path)
 source=mysql_backup_source(path,manifest)
 raw=path/'mysql.sql'
 if source!=raw:
  if raw.exists():
   if raw.is_symlink() or core.sha(raw)!=manifest['mysql_sql_sha256']:
    raise ValueError('SQL-restbestand wijkt af')
   raw.unlink()
   sync_backup_directory(path)
  return source
 target=path/'mysql.sql.gz'
 with tempfile.TemporaryDirectory(prefix='.mysql-compress-',dir=path) as tmp:
  staged=Path(tmp)/target.name
  with raw.open('rb') as stream:
   digest=write_mysql_gzip(stream,staged)
  if digest!=manifest['files']['mysql.sql']:
   raise ValueError('SQL-bron veranderde tijdens compressie')
  encoded=manifest|dict(files={k:v for k,v in manifest['files'].items() if k!='mysql.sql'},
                        mysql_sql_sha256=digest)
  encoded['files'][target.name]=core.sha(staged)
  mysql_backup_source(staged.parent,encoded)
  staged.replace(target)
  sync_backup_directory(path)
  secret_json(manifest_path,encoded)
  with manifest_path.open('rb') as recorded:os.fsync(recorded.fileno())
  sync_backup_directory(path)
  raw.unlink()
  sync_backup_directory(path)
 return target

def env_file(path):
 # The production env uses plain KEY=value records; do not execute it as shell code.
 result={}
 for line in Path(path).read_text().splitlines():
  if not line.strip() or line.lstrip().startswith('#'):continue
  key,sep,value=line.partition('=')
  if not sep or not re.fullmatch('[A-Z][A-Z0-9_]*',key):raise ValueError('Onbekende env-regel')
  result[key]=value.strip().strip('"').strip("'")
 return result

def write_env(path,values,systemd=True):
 if any('\n' in str(v) or '\r' in str(v) for v in values.values()):raise ValueError('Meerregelige env-waarde')
 Path(path).write_text(''.join(k+'='+(json.dumps(str(v),ensure_ascii=False) if systemd else str(v))+'\n' for k,v in sorted(values.items())));os.chmod(path,0o600)

MYSQL_CLIENT=r'''
set -euo pipefail
client="$1"; shift
password="${MYSQL_ROOT_PASSWORD:?}"
password="${password//\\/\\\\}"; password="${password//\"/\\\"}"
exec 3< <(printf '[client]\nuser=root\npassword="%s"\n' "$password")
child=$!; status=0
"$client" --defaults-extra-file=/dev/fd/3 "$@" || status=$?
exec 3<&-; wait "$child" 2>/dev/null || true
exit "$status"
'''

def docker_mysql(container,client='mysql',args=()):
 if client not in ('mysql','mysqldump'):raise ValueError('Onbekende MySQL-client')
 return ['docker','exec','-i',container,'bash','-lc',MYSQL_CLIENT,'bash',client,*args]

def inspect_container(name):return json.loads(run(['docker','inspect',name],capture_output=True,text=True).stdout)[0]
def production_identity():
 result={}
 for name in ('meijendel-mysql','shiny_meijendel'):
  m=inspect_container(name);result[name]=dict(id=m['Id'],image=m['Image'],restarts=m['RestartCount'],started=m['State']['StartedAt'])
 for path in (Path('/etc/caddy/Caddyfile'),STATE/'Meijendel.commit',STATE/'VWG_M.commit'):
  result[str(path)]={'sha256':core.sha(path),'commit':path.read_text().strip()} if path.suffix=='.commit' else core.sha(path)
 return result

class LinuxHooks:
 def __init__(self,settings):
  self.s=settings;self.root=Path(settings['root']);self.private=self.root/'private';self.runtime=self.root/'runtime'
  if settings['trial']:guard_trial_layout(settings)
  self.db=settings['database'];self.mysql=settings['mysql'];self.p=settings['ports'];self.mysql_db=settings.get('mysql_database','Meijendel')
  if self.mysql_db not in ('Meijendel','meijendel'):raise ValueError('Onbekend ecologisch schema')
  if settings['trial'] and 'website_env' in settings:
   u=urllib.parse.urlsplit(settings['website_env']['DATABASE_URL'])
   if u.path!='/'+self.db or any(k in dict(urllib.parse.parse_qsl(u.query)) for k in ('dbname','database','service','host')):raise ValueError('Website moet de proefdatabase gebruiken')
  if not re.fullmatch('vwg_integral_[0-9a-f]{12}|vwg',self.db):raise ValueError('Ongeldige vaste database')
  self.log=self.private/'operations.log'
 def logged(self,args,**kw):
  with self.log.open('ab') as log:return run(args,stdout=log,stderr=log,**kw)
 def pg(self,args,**kw):return run(['sudo','-n','-u','postgres',*args],**kw)
 def pgsql(self,text,db=None):return self.pg(['psql','-X','-qAt','-v','ON_ERROR_STOP=1','-d',db or self.db,'-c',text],capture_output=True,text=True).stdout.strip()
 def sql(self,text,container=None):
  if self.s['trial'] and container=='meijendel-mysql' and not text.lstrip().upper().startswith('SELECT '):raise ValueError('Productie is tijdens de proef uitsluitend leesbaar')
  text=text.replace('Meijendel',self.mysql_db)
  return run(docker_mysql(container or self.mysql,args=('--batch','--skip-column-names','--default-character-set=utf8mb4')),input=text,capture_output=True,text=True).stdout.strip()
 def mysql_fingerprint(self):
  names=self.sql("SELECT table_name FROM information_schema.tables WHERE table_schema='Meijendel' ORDER BY table_name;").splitlines()
  if not names or any(not re.fullmatch('[A-Za-z0-9_]+',n) for n in names):raise ValueError('Onverwachte tabelinventaris')
  return self.sql('CHECKSUM TABLE '+','.join('`Meijendel`.`'+n+'`' for n in names)+' EXTENDED;').splitlines()
 def pg_fingerprint(self):
  result={};names=self.pgsql("SELECT schemaname||'.'||tablename FROM pg_tables WHERE schemaname NOT IN ('pg_catalog','information_schema') ORDER BY 1;").splitlines()
  for name in names:
   if not re.fullmatch(r'[A-Za-z0-9_]+\.[A-Za-z0-9_]+',name):raise ValueError('Onbekende CMS-tabelnaam')
   quoted='.'.join('"'+part+'"' for part in name.split('.'))
   result[name]=self.pgsql("SELECT count(*)||':'||md5(coalesce(string_agg(row_to_json(t)::text,E'\\n' ORDER BY row_to_json(t)::text),'')) FROM "+quoted+' t;')
  return result
 def capture_files(self,source,archive):
  with Path(archive).open('wb') as out,self.log.open('ab') as log:
   run(['sudo','-n','-u','www-data','tar','--hard-dereference','-C',source,'-cf','-','.'],stdout=out,stderr=log)
  import tarfile
  with tarfile.open(archive) as tar:
   for member in tar.getmembers():
    if not (member.isfile() or member.isdir()) or Path(member.name).is_absolute() or '..' in Path(member.name).parts:raise ValueError('Bijzondere link/pad in gedeelde appbestanden')
 def unpack_files(self,archive,target):
  target=Path(target);target.mkdir(mode=0o750);os.chown(target,33,33)
  with Path(archive).open('rb') as data,self.log.open('ab') as log:run(['sudo','-n','-u','www-data','tar','--no-same-owner','--no-same-permissions','-C',target,'-xf','-'],stdin=data,stdout=log,stderr=log)
 def files_fingerprint(self):
  code="import hashlib,os,pathlib,sys;root=pathlib.Path(sys.argv[1]);h=hashlib.sha256();files=sorted(p for p in root.rglob('*') if p.is_file());[(h.update(str(p.relative_to(root)).encode()+b'\\0'),h.update(hashlib.sha256(p.read_bytes()).digest())) for p in files];print(h.hexdigest())"
  return run(['sudo','-n','-u','www-data','python3','-c',code,self.s['website_data']],capture_output=True,text=True).stdout.strip()
 def restore_files(self,archive):
  import uuid
  target=self.runtime/('data-restore-'+uuid.uuid4().hex);self.unpack_files(archive,target)
  # Unprivileged writes through a pinned destination directory; no root copy/chown
  # through user-controlled document paths.
  fd=os.open(self.s['website_data'],os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
  try:
   def drop():os.setgroups([]);os.setgid(33);os.setuid(33)
   with self.log.open('ab') as log:run(['rsync','-a','--delete','--no-owner','--no-group',str(target)+'/',f'/proc/self/fd/{fd}/'],pass_fds=(fd,),preexec_fn=drop,stdout=log,stderr=log)
  finally:os.close(fd);shutil.rmtree(target)
 def snapshot(self,path):
  print('INTEGRAL_STEP='+'snapshot',flush=True)
  path.mkdir(parents=True,mode=0o700)
  dump=path/'mysql.sql.gz'
  cmd=docker_mysql(self.mysql,'mysqldump',('--single-transaction','--quick','--routines','--events','--triggers','--hex-blob','--set-gtid-purged=OFF','--no-tablespaces',self.mysql_db))
  with (path/'dump.log').open('wb') as err,subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=err) as proc:
   sql_sha256=write_mysql_gzip(proc.stdout,dump)
   if proc.wait():raise RuntimeError('MySQL-back-up mislukt; zie besloten dump.log')
  with (path/'cms.dump').open('wb') as out:self.pg(['pg_dump','--format=custom',self.db],stdout=out)
  # Live website/historical objects are preserved from this database, not a stale local fixture.
  names=self.sql("SELECT table_name FROM information_schema.tables WHERE table_schema='Meijendel';").splitlines();owned=owned_objects(names)
  with (path/'website_objects.sql').open('wb') as out,(path/'dump.log').open('ab') as err:
   run(docker_mysql(self.mysql,'mysqldump',('--single-transaction','--no-tablespaces','--set-gtid-purged=OFF',self.mysql_db,*owned)),stdout=out,stderr=err)
  self.capture_files(self.s['website_data'],path/'app-data.tar')
  m=dict(files={name:core.sha(path/name) for name in (dump.name,'cms.dump','website_objects.sql','app-data.tar')},mysql_sql_sha256=sql_sha256,filesystem=self.files_fingerprint(),mysql=self.mysql_fingerprint(),cms=self.pg_fingerprint(),owned=self.owned_fingerprint(),database=self.database_metadata())
  if not self.s['trial']:self.snapshot_production_files(path,m)
  secret_json(path/'backup.json',m)
 def import_mysql(self,path,reset=False):
  if reset:self.sql('SET SESSION sql_log_bin=0; DROP DATABASE IF EXISTS Meijendel; CREATE DATABASE Meijendel CHARACTER SET utf8mb4;')
  path=Path(path)
  source=gzip.open(path,'rb') if path.suffix=='.gz' else path.open('rb')
  with source as src,self.log.open('ab') as log:
   proc=subprocess.Popen(docker_mysql(self.mysql,args=('--binary-mode=1',self.mysql_db)),stdin=subprocess.PIPE,stdout=log,stderr=log)
   try:
    proc.stdin.write(b'SET SESSION sql_log_bin=0;\n');shutil.copyfileobj(src,proc.stdin,1024*1024);proc.stdin.close()
   except Exception:
    proc.stdin.close();proc.wait();raise
   if proc.wait()!=0:raise RuntimeError('MySQL-import mislukt; zie besloten operations.log')
 def owned_fingerprint(self):
  names=owned_objects(self.sql("SELECT table_name FROM information_schema.tables WHERE table_schema='Meijendel';").splitlines())
  result=run(docker_mysql(self.mysql,'mysqldump',('--single-transaction','--no-tablespaces','--set-gtid-purged=OFF','--skip-comments','--skip-dump-date','--order-by-primary',self.mysql_db,*names)),capture_output=True)
  return hashlib.sha256(result.stdout).hexdigest()
 def database_metadata(self):
  value=self.pgsql("SELECT json_build_object('owner',pg_get_userbyid(datdba),'acl',(SELECT json_agg(json_build_object('role',CASE WHEN grantee=0 THEN 'PUBLIC' ELSE pg_get_userbyid(grantee) END,'privilege',privilege_type,'grantable',is_grantable) ORDER BY grantee,privilege_type) FROM aclexplode(coalesce(datacl,acldefault('d',datdba))))) FROM pg_database WHERE datname='"+self.db+"';",'postgres')
  return json.loads(value)
 def restore_pg(self,path,metadata):
  self.pgsql("SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname='"+self.db+"' AND pid<>pg_backend_pid();",'postgres')
  self.pg(['dropdb',self.db],stdout=subprocess.DEVNULL);self.pg(['createdb','--template=template0','--owner='+metadata['owner'],self.db],stdout=subprocess.DEVNULL)
  with Path(path).open('rb') as source,self.log.open('ab') as log:self.pg(['pg_restore','--exit-on-error','--dbname='+self.db],stdin=source,stdout=log,stderr=log)
  self.pgsql('REVOKE ALL ON DATABASE "'+self.db+'" FROM PUBLIC;','postgres')
  for grant in metadata['acl']:
   role=grant['role'];privilege=grant['privilege']
   if not re.fullmatch('[A-Za-z_][A-Za-z0-9_]*',role) or privilege not in ('CONNECT','CREATE','TEMPORARY'):raise ValueError('Onverwacht databaserecht')
   target='PUBLIC' if role=='PUBLIC' else '"'+role+'"'
   self.pgsql('GRANT '+privilege+' ON DATABASE "'+self.db+'" TO '+target+(' WITH GRANT OPTION' if grant['grantable'] else '')+';','postgres')
 def restore(self,path):
  print('INTEGRAL_STEP='+'restore',flush=True)
  m=jsonfile(path/'backup.json')
  source=mysql_backup_source(path,m)
  if any(core.sha(path/name)!=digest for name,digest in m['files'].items() if name!=source.name):raise ValueError('Beschadigde herstelbron')
  self.import_mysql(source,reset=True);self.restore_pg(path/'cms.dump',m['database'])
  self.restore_files(path/'app-data.tar')
  if self.files_fingerprint()!=m['filesystem']:raise RuntimeError('Gedeelde appbestanden na herstel afwijkend')
  if self.mysql_fingerprint()!=m['mysql'] or self.pg_fingerprint()!=m['cms']:raise RuntimeError('Database-inhoud na herstel wijkt af')
  if not self.s['trial']:self.restore_production_files(path,m)
 def apply(self,package):
  print('INTEGRAL_STEP='+'apply',flush=True)
  m=jsonfile(package/'release.json')
  # Snapshot is the authoritative source for production-owned objects.
  before=jsonfile(self.root/'journal.json');backup=Path(before['backup'])
  self.import_mysql(package/m['mysql']['source'],reset=True);self.import_mysql(backup/'website_objects.sql')
  if self.owned_fingerprint()!=jsonfile(backup/'backup.json')['owned']:raise RuntimeError('Productie-eigen tabellen/views veranderd')
  if self.s['trial']:
   self.sql("CREATE TABLE IF NOT EXISTS Meijendel._release_probe(id int primary key,value varchar(100)); REPLACE INTO Meijendel._release_probe VALUES(1,'"+m['release_id']+"');")
   (Path(self.s['website_data'])/'_integral_release_probe').write_text(m['release_id']+'\n')
   self.pgsql("CREATE TABLE IF NOT EXISTS app._release_probe(id integer primary key,value text); INSERT INTO app._release_probe VALUES(1,'"+m['release_id']+"') ON CONFLICT(id) DO UPDATE SET value=excluded.value;")
  if getattr(self,'ndff_transition',False):check_ndff_import(self)
  self.apply_migrations(package,m)
 def apply_migrations(self,package,m):
  if not m['cms']['migrations']:return
  catalogue=INSTALL/'integral_migrations.json';secure_file(catalogue);allowed=jsonfile(catalogue)['files']
  for relative in m['cms']['migrations']:
   source=core.safe_path(package,'website/'+relative);digest=core.sha(source);name=source.name
   approved_migration(relative,digest,allowed)
   recorded=self.pgsql("SELECT sha256 FROM app.schema_migrations WHERE filename='"+name+"';")
   if recorded:
    if recorded!=digest:raise ValueError('Bestaande CMS-migratie gewijzigd')
    continue
   # Only SQL bytes approved during the separate hash-bound root installation.
   # No runtime role/eigendom changes and no package scripts executed as root.
   args=['psql','-X','--single-transaction','-v','ON_ERROR_STOP=1','-d',self.db,'-f','-','-c',"INSERT INTO app.schema_migrations(filename,sha256) VALUES('"+name+"','"+digest+"')"]
   with self.log.open('ab') as log:self.pg(args,input=source.read_bytes(),stdout=log,stderr=log)
 def unit_exists(self,unit):
  return run(['systemctl','show','-p','LoadState','--value',unit+'.service'],capture_output=True,text=True).stdout.strip()!='not-found'
 def stop(self):
  if not self.s['trial']:self.stop_production_writers()
  units=list(self.s['units'].values())
  if not self.s['trial']:units=['caddy','vwg-m-linux-app',self.s['units']['dashboard']]
  for unit in units:
   if self.unit_exists(unit):self.logged(['systemctl','stop',unit])
   if subprocess.run(['systemctl','is-active','--quiet',unit],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0:raise RuntimeError('Dienst nog actief: '+unit)
  q=subprocess.run(['docker','inspect',self.s['shiny']],capture_output=True,text=True)
  if q.returncode==0 and json.loads(q.stdout)[0]['State']['Running']:self.logged(['docker','stop',self.s['shiny']])
 def start_unit(self,role,command,env_path=None):
  unit=self.s['units'][role]
  self.logged(['systemctl','reset-failed',unit]) if self.unit_exists(unit) else None
  args=['systemd-run','--quiet','--collect','--unit='+unit,'--uid=www-data','--gid=www-data','--property=MemoryMax=512M']
  if env_path:args+=['--property=EnvironmentFile='+str(env_path)]
  args+=['--',*command];self.logged(args)
 def start(self,package):
  print('INTEGRAL_STEP='+'start',flush=True)
  if jsonfile(package/'release.json').get('legacy'):return self.start_legacy(package)
  m=jsonfile(package/'release.json');s=self.s
  link=package/'website/app/data';target=Path(s['website_data'])
  if link.is_symlink():
   if link.resolve()!=target.resolve():raise ValueError('Onjuiste gedeelde app/data-binding')
  elif link.exists():raise ValueError('Runtime app/data mag niet in het codepakket staan')
  else:link.symlink_to(target,target_is_directory=True)
  if not s['trial']:self.configure_production(package)
  values=dict(self.s['website_env']);values.update(MEIJENDEL_BOOTSTRAP_RELEASE='1',MEIJENDEL_RELEASE_MANIFEST=str(package/'release.json'),MEIJENDEL_BIND_HOST='127.0.0.1',VWG_INTEGRAL_WEBSITE_PORT=str(self.p['website']),VWG_EMAIL_DELIVERY_DISABLED='1' if s['trial'] else values.get('VWG_EMAIL_DELIVERY_DISABLED','0'),PYTHONDONTWRITEBYTECODE='1',VWG_MEDIA_ROOT=str(self.s['media_root']))
  file=self.private/'website.env';write_env(file,values)
  if s['trial']:self.start_unit('website',[str(BASE/'vwg-m-linux-app/.venv/bin/python'),str(Path(__file__).resolve()),'_website',str(package)],file)
  else:self.logged(['systemctl','daemon-reload']);self.logged(['systemctl','start','vwg-m-linux-app'])
  if s['trial']:self.start_unit('dashboard',['/usr/bin/python3',str(Path(__file__).resolve()),'_dashboard',str(self.root),str(self.p['dashboard'])])
  else:self.logged(['systemctl','start',s['units']['dashboard']])
  self.start_shiny(package,m)
  config=self.runtime/'Caddyfile';config.write_text(caddy_config(self.s['caddy_source'],trial=s['trial'],shiny_upstream=s.get('shiny_upstream') if s['trial'] else None));os.chmod(config,0o644)
  if s['trial']:
   parsed=subprocess.run(['/usr/bin/caddy','adapt','--adapter','caddyfile','--config',str(config)],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True)
   if parsed.returncode:raise RuntimeError('Caddy-proefconfiguratie afgewezen: '+parsed.stderr[:2000])
   self.start_unit('caddy',['/usr/bin/caddy','run','--adapter','caddyfile','--config',str(config)])
  else:self.logged(['systemctl','start','caddy'])
 def trial_address(self,name):
  if not self.s['trial'] or name not in (self.s['mysql'],self.s['shiny']):raise ValueError('Alleen een eigen proefbinding')
  item=inspect_container(name)
  if item['Config'].get('Labels',{}).get('vwgm.integral.commit')!=self.s['commit']:raise ValueError('Geen eigen proefcontainer')
  address=str(ipaddress.IPv4Address(item['NetworkSettings']['Networks'][self.s['network']]['IPAddress']))
  if not ipaddress.ip_address(address).is_private:raise ValueError('Geen intern proefadres')
  return address
 def bind_trial_mysql(self):
  address=self.trial_address(self.s['mysql'])
  connection=socket.create_connection((address,3306),timeout=5);connection.close()
  self.s['website_env'].update(MEIJENDEL_MYSQL_HOST=address,MEIJENDEL_MYSQL_PORT='3306')
  secret_json(self.private/'settings.json',self.s)
 def shiny_url(self):
  return 'http://'+(self.s['shiny_upstream'] if self.s['trial'] else '127.0.0.1:'+str(self.p['shiny']))+'/'
 def start_shiny(self,package,m):
  # Docker cannot create a nested bind target after its parent becomes read-only.
  mountpoint=package/'shiny/shiny_meijendel/app_cache'
  if mountpoint.is_symlink():raise ValueError('Onveilige cachemount')
  mountpoint.mkdir(mode=0o755,exist_ok=True)
  name=self.s['shiny'];old=subprocess.run(['docker','inspect',name],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  if old.returncode==0:self.logged(['docker','rm',name])
  cache=self.runtime/'shiny-cache';cache.mkdir(exist_ok=True);os.chown(cache,self.s['shiny_uid'],self.s['shiny_gid'])
  args=['docker','run','-d','--name',name,'--label','vwgm.integral.commit='+self.s['commit'],'--restart='+('no' if self.s['trial'] else 'unless-stopped')]
  if not self.s['trial']:args+=['-p','127.0.0.1:'+str(self.p['shiny'])+':3838']
  if self.s['trial']:args+=['--memory=1g','--cpus=0.75']
  else:
   old=self.s['original_shiny'];host=old['HostConfig']
   if host.get('Privileged'):raise ValueError('Geen geprivilegieerd Shiny-profiel')
   if host.get('Memory'):args+=['--memory='+str(host['Memory'])]
   if host.get('NanoCpus'):args+=['--cpus='+str(host['NanoCpus']/1e9)]
   for cap in host.get('CapDrop') or []:args+=['--cap-drop='+cap]
   for opt in host.get('SecurityOpt') or []:args+=['--security-opt='+opt]
   if host.get('ReadonlyRootfs'):args+=['--read-only']
   for dest,options in (host.get('Tmpfs') or {}).items():args+=['--tmpfs',dest+':'+options]
   if old['Config'].get('User'):args+=['--user',old['Config']['User']]
  if self.s['trial']:args+=['--network',self.s['network']]
  elif self.s['original_shiny']['HostConfig'].get('NetworkMode'):args+=['--network',self.s['original_shiny']['HostConfig']['NetworkMode']]
  for source,target in [(package,'/release'),(package/'shiny/shiny_meijendel','/srv/shiny-server/shiny_meijendel'),(package/'shiny/R','/srv/shiny-server/R')]:args+=['--mount',f'type=bind,src={source},dst={target},readonly']
  args+=['--mount',f'type=bind,src={cache},dst=/srv/shiny-server/shiny_meijendel/app_cache']
  for folder in ('trim','trim_msi_evg','groepen_grafieken','wintertellingen','output_ecologische_groepen'):
   args+=['--mount',f'type=bind,src={package / "www" / folder},dst=/srv/shiny-server/{folder},readonly']
  for key,value in dict(MEIJENDEL_BOOTSTRAP_RELEASE='1',MEIJENDEL_RELEASE_MANIFEST='/release/release.json',MEIJENDEL_BIND_HOST='127.0.0.1',MEIJENDEL_SQL_PATH='/release/'+core.sql_source(m),MEIJENDEL_SQL_MANIFEST_PATH='/release/'+core.sql_source(m)+'.manifest',MEIJENDEL_CACHE_MANIFEST_PATH='/release/'+str(Path(m['cache']['root']).with_suffix('.manifest')),MEIJENDEL_REQUIRE_PREBUILT_CACHE='1',MEIJENDEL_ALLOW_HISTORICAL_REHEARSAL='1' if m.get('historical_cache_rehearsal') and self.s['trial'] else '0').items():args+=['-e',key+'='+value]
  # Normal cache resolver expects the prebuilt RDS in app_cache.
  shutil.copy2(package/m['cache']['root'],cache/Path(m['cache']['root']).name);os.chmod(cache/Path(m['cache']['root']).name,0o644)
  self.logged(args+[self.s['shiny_image']])
  if self.s['trial']:
   self.s['shiny_upstream']=self.trial_address(self.s['shiny'])+':3838';secret_json(self.private/'settings.json',self.s)
 def get(self,url):
  with urllib.request.urlopen(url,timeout=10) as r:return r.read(),r.status,r.url
 def wait_services(self):
  urls=[f'http://127.0.0.1:{self.p[role]}/' for role in ('website','dashboard')]+[self.shiny_url()]
  if self.s['trial']:urls.append(f'http://127.0.0.1:{self.p["caddy"]}/')
  for url in urls:
   for _ in range(120):
    try:self.get(url);break
    except Exception:time.sleep(.5)
   else:raise RuntimeError('Dienst niet gereed: '+url)
 def health(self,package):
  print('INTEGRAL_STEP='+'health',flush=True)
  m=jsonfile(package/'release.json')
  if m.get('legacy'):return self.health_legacy()
  self.wait_services()
  body,_,url=self.get(f'http://127.0.0.1:{self.p["dashboard"]}/release-config.json')
  if json.loads(body)['release_id']!=m['release_id'] or '/releases/'+m['release_id']+'/www/' not in url:raise RuntimeError('Verkeerde dashboardversie')
  if 'bootstrap' in m:
   for port,path in [(self.p['dashboard'],'/outputs/bootstrap-presentatie-2026/bootstrap.html'),(self.p['website'],'/soorten/bootstrap.asp')]:
    body,_,_=self.get('http://127.0.0.1:'+str(port)+path)
    if hashlib.sha256(body).hexdigest()!=m['bootstrap']['html_sha256']:raise RuntimeError('Bootstrapbytes wijken af')
   for sid in (3,23,117,199):
    body,_,_=self.get(f'http://127.0.0.1:{self.p["website"]}/soorten/vogel.asp?id={sid}')
    if b'/soorten/bootstrap.asp?view=simple' not in body:raise RuntimeError('Geen actieve bootstrap op soortpagina')
  if 'group_index' in m:
   for port,path in [(self.p['dashboard'],'/outputs/aantalsindex-preview/bootstrap.html'),(self.p['website'],'/groepen/aantalsindex.asp')]:
    body,_,_=self.get('http://127.0.0.1:'+str(port)+path)
    if hashlib.sha256(body).hexdigest()!=m['group_index']['html_sha256']:raise RuntimeError('Aantalsindexbytes wijken af')
   body,_,_=self.get(f'http://127.0.0.1:{self.p["website"]}/groepen/bebouwing.asp')
   if b'/groepen/aantalsindex.asp?groepen=900' not in body:raise RuntimeError('Aantalsindex ontbreekt op gewone groepspagina')
  self.logged(['docker','exec','--user','shiny',self.s['shiny'],'Rscript','-e',"setwd('/srv/shiny-server/shiny_meijendel');source('helpers.R');source('../R/trim_bootstrap_preview.R');x<-load_meijendel_tables_cached(resolve_meijendel_sql_path());stopifnot(isTRUE(x$from_cache),max(x$data$territoria$jaar)=="+str(m['year_to'])+",TRUE);cat('LINUX_SHINY_DATA_OK\\n')"])
  for component in ('bootstrap','group_index'):
   if component in m:
    self.logged(['docker','exec','--user','shiny',self.s['shiny'],'Rscript','-e',
                 "setwd('/srv/shiny-server/shiny_meijendel');source('../R/trim_bootstrap_preview.R');stopifnot(!is.null(load_trim_bootstrap_preview(component='"+component+"')))"])
  if self.s['trial']:
   if (Path(self.s['website_data'])/'_integral_release_probe').read_text().strip()!=m['release_id']:raise RuntimeError('Verkeerde bestandversie')
   if self.sql('SELECT value FROM Meijendel._release_probe;')!=m['release_id'] or self.pgsql('SELECT value FROM app._release_probe;')!=m['release_id']:raise RuntimeError('Verkeerde databaseversie')
   for path in ('/bmp_meijendel_index.html','/shiny_meijendel/','/Meijendel.sql','/releases/'+m['release_id']+'/www/release-config.json'):
    try:self.get(f'http://127.0.0.1:{self.p["caddy"]}'+path)
    except urllib.error.HTTPError as e:
     if e.code not in (401,403):raise
    else:raise RuntimeError('Caddy beschermt de proefroute niet: '+path)
  if getattr(self,'fail_health',False):self.fail_health=False;raise RuntimeError('Opzettelijke Linux-healthfout')
  core.atomic_json(self.root/'health.json',dict(release_id=m['release_id'],year_to=m['year_to'],three_services=True,shared_bootstrap_sha256=m.get('bootstrap',{}).get('html_sha256'),group_index_sha256=m.get('group_index',{}).get('html_sha256'),shiny_cache_and_bootstrap=True,caddy_auth=self.s['trial']))
 def snapshot_production_files(self,path,m):
  m['host_files']={};m['active_timers']=getattr(self,'timers',[])
  m['dashboard_enabled']=subprocess.run(['systemctl','is-enabled','--quiet',self.s['units']['dashboard']],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0
  paths=[Path('/etc/caddy/Caddyfile'),Path('/etc/systemd/system')/(self.s['units']['dashboard']+'.service'),Path('/etc/systemd/system/vwg-m-baremetal-backup.service.d/50-integral.conf'),Path('/etc/systemd/system/vwg-m-linux-app.service.d/50-integral.conf'),STATE/'Meijendel.commit',STATE/'VWG_M.commit']
  for i,source in enumerate(paths):
   target='host-'+str(i)
   if source.is_symlink():raise ValueError('Onverwachte symlink in productieconfiguratie')
   m['host_files'][str(source)]={'backup':target if source.exists() else None,'mode':stat.S_IMODE(source.stat().st_mode) if source.exists() else None}
   if source.exists():shutil.copy2(source,path/target);m['files'][target]=core.sha(path/target)
 def restore_production_files(self,path,m):
  if not m.get('dashboard_enabled') and self.unit_exists(self.s['units']['dashboard']):self.logged(['systemctl','disable',self.s['units']['dashboard']])
  for name,item in m['host_files'].items():
   target=Path(name)
   if item['backup']:
    temp=target.with_name(target.name+'.integral-next');shutil.copy2(path/item['backup'],temp);os.chmod(temp,item['mode']);temp.replace(target)
   elif target.exists():target.unlink()
  self.timers=m.get('active_timers',[]);self.logged(['systemctl','daemon-reload'])
  if m.get('dashboard_enabled'):self.logged(['systemctl','enable',self.s['units']['dashboard']])
 def stop_production_writers(self):
  # Never interrupt an already-running backup/OCR/reminder worker.
  states=run(['systemctl','list-units','--type=service','--state=running','--no-legend','--plain','vwg-m-*'],capture_output=True,text=True).stdout
  active=[line.split()[0] for line in states.splitlines() if line.strip() and line.split()[0]!='vwg-m-linux-app.service']
  if active:raise RuntimeError('Wacht op actieve VWG-schrijver/back-up: '+','.join(active))
  timers=run(['systemctl','list-units','--type=timer','--state=active','--no-legend','--plain','vwg-m-*'],capture_output=True,text=True).stdout
  observed=[line.split()[0] for line in timers.splitlines() if line.strip()]
  self.timers=sorted(set(getattr(self,'timers',[]))|set(observed))
  if any(not re.fullmatch('vwg-m-[a-z0-9-]+.timer',n) for n in self.timers):raise ValueError('Onverwachte timer')
  if self.timers:self.logged(['systemctl','stop',*self.timers])
 def configure_production(self,package):
  unit=Path('/etc/systemd/system')/(self.s['units']['dashboard']+'.service')
  unit.write_text('[Unit]\nDescription=Meijendel integral dashboard\nAfter=network.target\n[Service]\nUser=www-data\nGroup=www-data\nExecStart=/usr/bin/python3 '+str(Path(__file__).resolve())+' _dashboard '+str(self.root)+' 18196\nRestart=always\n[Install]\nWantedBy=multi-user.target\n');os.chmod(unit,0o644)
  backup=Path('/etc/systemd/system/vwg-m-baremetal-backup.service.d/50-integral.conf');backup.parent.mkdir(parents=True,exist_ok=True)
  backup.write_text('[Service]\nExecStart=\nExecStart=/usr/bin/python3 '+str(INSTALL/'integral_backup.py')+' --wait-for-deploy-lock\n');os.chmod(backup,0o644)
  self.logged(['systemctl','daemon-reload']);self.logged(['systemctl','enable',self.s['units']['dashboard']])
  env=self.private/'website.env';drop=Path('/etc/systemd/system/vwg-m-linux-app.service.d/50-integral.conf');drop.parent.mkdir(parents=True,exist_ok=True)
  text='[Service]\nWorkingDirectory='+str(package/'website')+'\nEnvironmentFile='+str(env)+'\nExecStart=\nExecStart=/srv/vwgm/vwg-m-linux-app/.venv/bin/python '+str(Path(__file__).resolve())+' _website '+str(package)+'\n'
  temp=drop.with_name(drop.name+'.next');temp.write_text(text);os.chmod(temp,0o644);temp.replace(drop)
  config=Path('/etc/caddy/Caddyfile');text=caddy_config(self.s['caddy_source'],False);temp=config.with_name('Caddyfile.integral-next');temp.write_text(text);os.chmod(temp,0o644)
  self.logged(['caddy','validate','--adapter','caddyfile','--config',temp]);temp.replace(config)
 def start_legacy(self,package):
  spec=jsonfile(package/'legacy.json')['shiny'];name='shiny_meijendel'
  if subprocess.run(['docker','inspect',name],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0:self.logged(['docker','rm',name])
  env=self.private/'legacy-shiny.env';write_env(env,dict(item.split('=',1) for item in spec['Config']['Env']),systemd=False)
  args=['docker','run','-d','--name',name,'--env-file',str(env)]
  user=spec['Config'].get('User')
  if user:args+=['--user',user]
  policy=spec['HostConfig']['RestartPolicy']['Name'];args+=['--restart='+policy]
  for mount in spec['Mounts']:
   if mount['Type']!='bind':raise ValueError('Oorspronkelijke Shiny heeft onbekend mounttype')
   args+=['--mount','type=bind,src='+mount['Source']+',dst='+mount['Destination']+('' if mount['RW'] else ',readonly')]
  for target,bindings in (spec['HostConfig'].get('PortBindings') or {}).items():
   for b in bindings or []:args+=['-p',b['HostIp']+':'+b['HostPort']+':'+target]
  if spec['HostConfig'].get('Memory'):args+=['--memory='+str(spec['HostConfig']['Memory'])]
  args+=[spec['Image'],*(spec['Config'].get('Cmd') or [])];self.logged(args)
  self.logged(['systemctl','daemon-reload']);self.logged(['systemctl','start','vwg-m-linux-app','caddy'])
 def health_legacy(self):
  for port in (8091,3838):
   for _ in range(120):
    try:self.get('http://127.0.0.1:'+str(port)+'/');break
    except Exception:time.sleep(.5)
   else:raise RuntimeError('Oorspronkelijke dienst start niet')
  if inspect_container('shiny_meijendel')['Image']!=self.s['original_shiny']['Image']:raise RuntimeError('Oorspronkelijke Shiny-image wijkt af')


def safe_extract(archive,destination):
 import tarfile
 if destination.exists():raise ValueError('Nieuw uitpakpad vereist')
 destination.mkdir(mode=0o700,parents=True)
 with tarfile.open(archive,'r:gz') as tar:
  expanded=sql_size=0
  for count,item in enumerate(tar,1):
   if not (item.isfile() or item.isdir()) or '\\' in item.name or item.size<0:
    raise ValueError('Geen links of bijzondere archiefbestanden')
   expanded+=item.size
   if count>100000 or expanded>16*GIB:raise ValueError('Archief groter dan releasegrens')
   if item.name in ('payload/data/meijendel.sql','payload/data/Meijendel.sql'):sql_size+=item.size
  members=tar.getmembers()
  if sys.platform=='linux' and shutil.disk_usage(destination).free<core.integral_workspace_bytes(expanded,sql_size):raise ValueError('Onvoldoende ruimte voor pakket, proefdata, drie backups en 8GiB reserve')
  for item in members:
   path=core.safe_path(destination,item.name)
   if item.isdir():path.mkdir(parents=True,exist_ok=True,mode=0o755)
   else:
    path.parent.mkdir(parents=True,exist_ok=True,mode=0o755)
    with tar.extractfile(item) as source,path.open('xb') as target:shutil.copyfileobj(source,target)
    os.chmod(path,0o644);os.utime(path,(item.mtime,item.mtime))

PRESENTATION_SCHEMA = 'meijendel-presentation-delta-v1'
PRESENTATION_LIMIT = 32 * 1024**2
PRESENTATION_METADATA = {'release_id','files','bootstrap','group_index','source_commits','gateway_package_sha256'}


def presentation_path(name):
 relative=Path(name)
 if not re.fullmatch(r'[A-Za-z0-9_. /-]+',name) or relative.is_absolute() or relative.as_posix()!=name:
  return False
 if any(part.startswith('.') or part in {'__pycache__','app_cache'} for part in relative.parts):
  return False
 if name in {'website/app/data','website/app/static/uploads'} or name.startswith(('website/app/data/','website/app/static/uploads/')):
  return False
 return (name.startswith(('website/app/','website/docs/handleidingen/','shiny/R/',
                          'shiny/shiny_meijendel/','www/groepen_grafieken/',
                          'www/outputs/aantalsindex-preview/','www/outputs/bootstrap-presentatie-2026/'))
         or name in core.DASHBOARD_TRIM_ASSETS
         or name in {'website/scripts/update_trim_manual_contract.py','www/release-config.json'}
         or (relative.parent==Path('www') and relative.suffix in {'.html','.css','.js'}))


def presentation_changes(old,new):
 if any(old.get(key)!=new.get(key) for key in (old.keys()|new.keys())-PRESENTATION_METADATA):
  raise ValueError('Presentatiepakket verandert de gegevens- of runtimebinding')
 original=old['files'];candidate=new['files']
 changes={name:candidate.get(name) for name in original.keys()|candidate.keys()
          if original.get(name)!=candidate.get(name)}
 if any(name in core.DASHBOARD_TRIM_ASSETS and (name not in original or digest is None)
        for name,digest in changes.items()):
  raise ValueError('TRIM-presentatie mag alleen bestaande analysebestanden vervangen')
 if not changes or any(not presentation_path(name) for name in changes):
  raise ValueError('Presentatiepakket bevat wijzigingen buiten de web- of Shiny-presentatie')
 return changes


def is_presentation_archive(path):
 if path.stat().st_size>PRESENTATION_LIMIT:return False
 with tarfile.open(path,'r:gz') as bundle:
  first=bundle.next()
  return first is not None and first.name=='presentation.json'


def assemble_presentation(archive,base,commit):
 root=CONTROL/'production'
 active=core.current(root)
 if active is None or active.parent!=root/'releases':
  raise ValueError('Geen beheerde actieve basisrelease')
 old=jsonfile(active/'release.json')
 with tarfile.open(archive,'r:gz') as bundle:
  members={};total=0
  for item in bundle:
   total+=item.size
   if not item.isfile() or item.size<0 or total>PRESENTATION_LIMIT or len(members)>=256 or item.name in members:
    raise ValueError('Ongeldig presentatiearchief')
   members[item.name]=item
  meta=json.load(bundle.extractfile(members['presentation.json']))
  if meta.get('schema')!=PRESENTATION_SCHEMA or meta.get('base_release')!=active.name:
   raise ValueError('Presentatiepakket hoort bij een andere actieve release')
  if meta.get('base_manifest_sha256')!=core.sha(active/'release.json'):
   raise ValueError('Actief releasemanifest is gewijzigd')
  base_commits={name:old['source_commits'][name] for name in ('Meijendel','VWG_M')}
  if meta.get('base_commits')!=base_commits or any(
      (STATE/(name+'.commit')).read_text().strip()!=value for name,value in base_commits.items()):
   raise ValueError('Actieve productiecommits wijken af van de basisrelease')
  new=meta['release'];receipt=meta['receipt']
  if {'source_commits','gateway_package_sha256'} & new.keys():
   raise ValueError('Presentatiepakket mag geen actieve releasestatus opnemen')
  verify_production_intent(receipt,new);guard_payload(new)
  if new['release_id']==active.name or receipt.get('commits',{}).get('Meijendel')!=commit:
   raise ValueError('Presentatiepakket heeft geen passende nieuwe release-identiteit')
  if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,99}',new['release_id']):
   raise ValueError('Ongeldige release-identiteit')
  changes=presentation_changes(old,new)
  if changes!=meta.get('changed_files') or set(members)!={'presentation.json'}|{'delta/'+name for name,value in changes.items() if value is not None}:
   raise ValueError('Archief en manifest noemen verschillende wijzigingen')
  if shutil.disk_usage(base.parent).free<total+GIB:
   raise ValueError('Onvoldoende ruimte voor presentatiebestanden en 1 GiB reserve')
  payload=base/'payload'
  for name,value in new['files'].items():
   target=core.safe_path(payload,name)
   target.parent.mkdir(parents=True,exist_ok=True)
   if name in changes:
    with bundle.extractfile(members['delta/'+name]) as source,target.open('xb') as destination:
     shutil.copyfileobj(source,destination)
    target.chmod(0o644)
    if core.sha(target)!=value:raise ValueError('Presentatiebestand wijkt af: '+name)
   else:
    os.link(core.safe_path(active,name),target)
 secret_json(base/'presentation.json',{key:meta[key] for key in ('schema','base_release','base_manifest_sha256','base_commits')})
 core.atomic_json(payload/'release.json',new)
 core.atomic_json(base/'receipt.json',receipt)
 verify_release(base,commit)


COMPONENT_SCHEMA = 'vwgm-website-component-plan-v1'
COMPONENT_SQL = re.compile(r'website/sql/[0-9]{1,4}_[a-z0-9_]+\.sql')
COMPONENT_HASH = re.compile(r'[a-f0-9]{64}')


def website_component_changes(active,plan):
 changes={}
 for name,hashes in plan['files'].items():
  if (not name.startswith(('website/app/','website/docs/handleidingen/')) or not presentation_path(name)
      or active['files'].get(name)!=hashes['before'] or not COMPONENT_HASH.fullmatch(hashes['after'])):
   raise ValueError('Componentbestand valt buiten de website of wijkt af van de actieve basis: '+name)
  changes[name]=hashes['after']
 if not changes:raise ValueError('Lege websitecomponent')
 migrations=plan['postgresql_migrations']
 previous=max((int(Path(name).name.split('_',1)[0]) for name in active['cms']['migrations']),default=0)
 for item in migrations:
  name=item['path'];digest=item['sha256']
  if (not COMPONENT_SQL.fullmatch(name) or name in active['files'] or name in changes
      or not COMPONENT_HASH.fullmatch(digest)):
   raise ValueError('Ongeldig of bestaand PostgreSQL-migratiebestand: '+name)
  number=int(Path(name).name.split('_',1)[0])
  if number<=previous:raise ValueError('Ongeldige volgorde van PostgreSQL-migraties')
  changes[name]=digest
  previous=number
 return changes


def component_migration_statement(source):
 text=source.decode('utf-8').strip()
 # Strip only an outer pair. PostgreSQL rejects transaction commands in
 # the dynamic SQL, including commands nested in a migration body.
 outer=re.fullmatch(r'(?is)BEGIN\s*;\s*(.*?)\s*COMMIT\s*;',text)
 if outer:text=outer.group(1)
 tag='$vwgm_'+hashlib.sha256(source).hexdigest()+'$'
 block='$vwgm_component$'
 if not text or tag in text or block in text:
  raise ValueError('Onbruikbare SQL-migratie')
 return 'DO '+block+' BEGIN EXECUTE '+tag+text+tag+'; END; '+block


def is_component_archive(archive):
 if archive.stat().st_size>PRESENTATION_LIMIT+1024**2:return False
 try:
  with tarfile.open(archive,'r:') as bundle:
   first=bundle.next()
   return first is not None and first.name=='website-component.json'
 except tarfile.ReadError:
  return False


def assemble_website_component(archive,base,commit):
 root=CONTROL/'production';active=core.current(root)
 if active is None or active.parent!=root/'releases':
  raise ValueError('Geen beheerde actieve websitebasis')
 old=core.verify(active)
 base_commits={name:old['source_commits'][name] for name in ('Meijendel','VWG_M')}
 if commit!=base_commits['Meijendel'] or any(
     (STATE/(name+'.commit')).read_text().strip()!=value for name,value in base_commits.items()):
  raise ValueError('Actieve productiecommits wijken af van de componentbasis')
 with tarfile.open(archive,'r:') as bundle:
  members={};total=0
  for item in bundle:
   total+=item.size
   if (not item.isfile() or item.size<0 or item.name in members or len(members)>=2048
       or total>PRESENTATION_LIMIT+1024**2):
    raise ValueError('Ongeldig websitecomponentarchief')
   members[item.name]=item
  meta=members.pop('website-component.json')
  if meta.size>1024**2 or total-meta.size>PRESENTATION_LIMIT:
   raise ValueError('Websitecomponent overschrijdt de opslaggrens')
  with bundle.extractfile(meta) as source:plan=json.load(source)
  candidate=plan['candidate_vwg_m_commit']
  if (plan['schema']!=COMPONENT_SCHEMA or plan['base_release']!=active.name
      or plan['base_manifest_sha256']!=core.sha(active/'release.json')
      or plan['production_commits']!=base_commits or not re.fullmatch('[a-f0-9]{40}',candidate)
      or candidate==base_commits['VWG_M']):
   raise ValueError('Websitecomponent hoort bij een andere actieve basis')
  changes=website_component_changes(old,plan)
  if set(members)!=set(changes):raise ValueError('Websitecomponent en archief verschillen')
  if shutil.disk_usage(base.parent).free<total+GIB:
   raise ValueError('Onvoldoende ruimte voor de websitecomponent en de PostgreSQL-terugval')
  payload=base/'payload'
  files=old['files']|changes
  for name,digest in files.items():
   target=core.safe_path(payload,name)
   target.parent.mkdir(parents=True,exist_ok=True)
   if name in changes:
    with bundle.extractfile(members[name]) as source,target.open('xb') as destination:
     shutil.copyfileobj(source,destination)
    if core.sha(target)!=digest:raise ValueError('Websitebestand wijkt af: '+name)
    target.chmod(0o644)
   elif name!='www/release-config.json':
    os.link(core.safe_path(active,name),target)
  release_id='website-'+core.sha(archive)[:40]
  config=payload/'www/release-config.json'
  core.atomic_json(config,jsonfile(active/'www/release-config.json')|{'release_id':release_id})
  files['www/release-config.json']=core.sha(config)
  migrations=[item['path'].removeprefix('website/') for item in plan['postgresql_migrations']]
  manifest={k:v for k,v in old.items() if k not in {'source_commits','gateway_package_sha256'}}
  manifest.update(release_id=release_id,files=files,cms=old['cms']|{'migrations':old['cms']['migrations']+migrations})
  commits=old['source_commits']|{'VWG_M':candidate}
  receipt=dict(schema='meijendel-integral-gateway-v1',commits=commits,intent='production',
               canonical_export_validated=True,source_hash=old['source_hash'],year_to=old['year_to'])
  core.atomic_json(payload/'release.json',manifest)
  core.atomic_json(base/'receipt.json',receipt)
  secret_json(base/'presentation.json',dict(schema=COMPONENT_SCHEMA,base_release=active.name,
              base_manifest_sha256=plan['base_manifest_sha256'],base_commits=base_commits,migrations=migrations))
  verify_release(base,commit)
 if migrations:
  h=LinuxHooks(jsonfile(root/'private/settings.json'))
  component_migrations(h,payload,migrations)


def is_website_component(base):
 marker=base/'presentation.json'
 if marker.is_symlink():raise ValueError('Symbolische koppeling in pakkettype')
 return marker.is_file() and jsonfile(marker).get('schema')==COMPONENT_SCHEMA


def unpack_release(archive,base,commit,*,component_only=False):
 with tempfile.TemporaryDirectory(prefix='.release-',dir=base.parent) as scratch:
  candidate=Path(scratch)/'verified'
  if is_component_archive(archive):
   assemble_website_component(archive,candidate,commit)
  elif component_only:
   raise ValueError('Deze ingang aanvaardt uitsluitend een websitecomponent')
  elif is_presentation_archive(archive):
   assemble_presentation(archive,candidate,commit)
  else:
   if shutil.disk_usage(BASE).free<28*GIB:
    raise RuntimeError('Minder dan 28GiB vrij; volledige release niet gestart')
   safe_extract(archive,candidate)
   if (candidate/'presentation.json').exists():
    raise ValueError('Ongeldig formaat voor een presentatiepakket')
  candidate.rename(base)


def freeze(commit,digest,*,allow_inbox=True):
 if not re.fullmatch('[0-9a-f]{64}',digest):raise ValueError('Exacte pakkethash vereist')
 source=STATE/'integral-inbox'/(commit+'.tar.gz');base=CONTROL/'packages'/digest
 if base.exists() or base.is_symlink():
  root_directory(base,0o700)
  secure_file(base/'sealed.json')
  if jsonfile(base/'sealed.json')!={'commit':commit,'sha256':digest}:raise ValueError('Verkeerde verzegeling')
 else:
  if not allow_inbox:raise ValueError('Pakket ontbreekt in de afgeschermde ontvangst')
  source_stat=source.lstat()
  if not stat.S_ISREG(source_stat.st_mode) or source.is_symlink():raise ValueError('Geen regulier pakket')
  if source_stat.st_size>PRESENTATION_LIMIT and shutil.disk_usage(BASE).free<28*GIB:
   raise RuntimeError('Minder dan 28GiB vrij; volledige release niet gestart')
  archive=CONTROL/'packages'/(digest+'.tar.gz');root_directory(archive.parent,0o700)
  fd=os.open(source,os.O_RDONLY|os.O_NOFOLLOW)
  with os.fdopen(fd,'rb') as src,archive.open('xb') as out:shutil.copyfileobj(src,out,1024*1024)
  os.chmod(archive,0o600)
  if core.sha(archive)!=digest:raise ValueError('Pakkethash wijkt af')
  try:
   unpack_release(archive,base,commit)
   secret_json(base/'sealed.json',dict(commit=commit,sha256=digest))
  finally:
   archive.unlink()
 receipt,m=verify_release(base,commit)
 return base,receipt,m


def verify_release(base,commit):
 receipt=jsonfile(base/'receipt.json')
 if set(receipt.get('commits',{}))!={'Meijendel','VWG_M','VWG_Project'} or any(not re.fullmatch('[0-9a-f]{40}',v) for v in receipt['commits'].values()):raise ValueError('Onbekende commitvelden')
 if receipt.get('schema')!='meijendel-integral-gateway-v1' or receipt['commits']['Meijendel']!=commit or not re.fullmatch('[0-9a-f]{40}',receipt['commits'].get('VWG_M','')):raise ValueError('Releasecommits ontbreken')
 package=base/'payload';m=core.verify(package);guard_payload(m)
 if m.get('source_hash')!=receipt.get('source_hash') or m['year_to']!=receipt['year_to']:raise ValueError('Ontvangstbewijs en payload verschillen')
 return receipt,m


def receive_archive(path,size,digest,source):
 checksum=hashlib.sha256()
 remaining=size
 output=path.open('xb') if path is not None else contextlib.nullcontext()
 with output as out:
  while remaining:
   block=source.read(min(1024*1024,remaining))
   if not block:raise ValueError('Pakketstream is afgebroken')
   if out is not None:out.write(block)
   checksum.update(block);remaining-=len(block)
  if source.read(1):raise ValueError('Pakketstream bevat meer bytes dan opgegeven')
  if checksum.hexdigest()!=digest:raise ValueError('Pakkethash wijkt af')


def production_preflight(receipt,manifest,*,root_owned=True):
 commits={}
 for name in ('Meijendel','VWG_M'):
  path=STATE/(name+'.commit')
  if root_owned:secure_file(path)
  value=path.read_text().strip()
  if not re.fullmatch('[0-9a-f]{40}',value):raise ValueError('Ongeldige geregistreerde productiecommit: '+name)
  commits[name]=value
 return dict(stage='preflight',source_hash=manifest['source_hash'],year_to=manifest['year_to'],
             commits=receipt['commits'],production_commits=commits)


def receive_release(commit,digest,size,source,*,component_only=False):
 limit=PRESENTATION_LIMIT+1024**2 if component_only else MAX_RECEIVE_BYTES
 if not 0<size<=limit:raise ValueError('Pakketgrootte valt buiten de ontvangstgrens')
 queue_check('check',digest)
 package_root=root_directory(CONTROL/'packages',0o700)
 active=current_release_identity(required=False)
 if FINALIZATION_STATE.exists() or FINALIZATION_STATE.is_symlink():secure_file(FINALIZATION_STATE);state=jsonfile(FINALIZATION_STATE)
 else:state=None
 check_upload_admission(active,state,digest,shutil.disk_usage(package_root).free,size)
 sealed=package_root/digest
 if sealed.exists() or sealed.is_symlink():
  base,receipt,manifest=freeze(commit,digest,allow_inbox=False)
  if component_only and not is_website_component(base):
   raise ValueError('Deze ingang aanvaardt uitsluitend een websitecomponent')
  check_production_release('apply',base,receipt,manifest)
  response=jsonfile(base/'preflight.json')
  if response.get('archive_sha256')!=digest or response.get('archive_bytes')!=size:
   raise ValueError('Pakketgrootte of SHA-256 komt niet overeen met de bestaande ontvangst')
  receive_archive(None,size,digest,source)
  queue_check('check',digest)
  return response
 # Keep the existing low-space guard for the integral release, plus an upload budget.
 upload_reserve=max(size+MIN_FINALIZED_FREE_BYTES,GIB if size<=PRESENTATION_LIMIT else max(28*GIB,size+8*GIB))
 if shutil.disk_usage(package_root).free<upload_reserve:
  raise RuntimeError('Onvoldoende vrije ruimte om het pakket te ontvangen')
 with tempfile.TemporaryDirectory(prefix='.receive-',dir=package_root) as scratch:
  scratch=Path(scratch);archive=scratch/'archive';base=scratch/'verified'
  receive_archive(archive,size,digest,source)
  if component_only:unpack_release(archive,base,commit,component_only=True)
  else:unpack_release(archive,base,commit)
  if shutil.disk_usage(package_root).free<MIN_FINALIZED_FREE_BYTES:
   raise RuntimeError('Na uitpakken blijft minder dan 36 GiB vrij')
  allowed={'payload','receipt.json','presentation.json'} if (base/'presentation.json').is_file() else {'payload','receipt.json'}
  if {item.name for item in base.iterdir()}!=allowed:
   raise ValueError('Onbekend bestand op hoofdniveau van het pakket')
  receipt,manifest=verify_release(base,commit)
  verify_production_intent(receipt,manifest)
  payload=base/'payload'
  contents={str(item.relative_to(payload)) for item in payload.rglob('*') if item.is_file()}
  if contents!=set(manifest['files'])|{'release.json'} or 'www/release-config.json' not in manifest['files']:
   raise ValueError('Pakket bevat niet-gecontroleerde bestanden of mist de releaseconfiguratie')
  response=production_preflight(receipt,manifest) | dict(archive_sha256=digest,archive_bytes=size)
  secret_json(base/'sealed.json',dict(commit=commit,sha256=digest))
  secret_json(base/'preflight.json',response)
  queue_check('check',digest)
  base.rename(sealed)
  return response


@contextlib.contextmanager
def global_lock():
 path=STATE/'production.lock'
 path.mkdir(mode=0o700)
 mutation_started=False
 def start_mutation(active=True):
  nonlocal mutation_started
  mutation_started=active
 try:
  yield start_mutation
 except BaseException:
  if mutation_started:
   print('BLOKKADE: uitkomst Meijendel niet bevestigd; de productielock blijft staan.',file=sys.stderr)
  else:
   path.rmdir()
  raise
 else:
  path.rmdir()


def queue_stage(stage):
 required=QUEUE_POLICY.exists() or QUEUE_POLICY.is_symlink()
 if stage in ('receive-component-queued','apply-component-queued'):
  secure_file(QUEUE_POLICY)
  return stage.removesuffix('-component-queued'),True
 if stage in ('apply-queued','receive-queued','finalize-plan-queued','finalize-queued','adopt-finalization-queued'):
  secure_file(QUEUE_POLICY)
  return stage.removesuffix('-queued'),True
 if required and stage!='preflight':
  raise ValueError('Actief VPS-wachtrijbeleid vereist de begrensde Meijendel-ingang')
 return stage,False


def queue_check(mode,digest):
 secure_file(QUEUE_HELPER)
 args=['/usr/bin/python3','-I',QUEUE_HELPER,mode,'meijendel-deploy',digest]
 if mode=='check':run(args,stdout=sys.stderr)
 else:run(args)


def _instant(value,label):
 try:parsed=datetime.fromisoformat(str(value).replace('Z','+00:00'))
 except ValueError as error:raise ValueError('Ongeldig tijdstip: '+label) from error
 if parsed.tzinfo is None or parsed.utcoffset() is None:raise ValueError('Tijdzone ontbreekt: '+label)
 return parsed.astimezone(timezone.utc)


def _proof_release_identity(proof):
 release=proof.get('pull_proof',{}).get('release',{})
 if set(release)!={'release_id','package_digest','vwg_m_commit','meijendel_commit'}:
  raise ValueError('Ketenbewijs mist de exacte release-identiteit')
 return {'release_id':release['release_id'],'package_digest':release['package_digest'],
         'commits':{'Meijendel':release['meijendel_commit'],'VWG_M':release['vwg_m_commit']}}


def _same_identity(left,right):
 return all(left.get(key)==right.get(key) for key in ('release_id','package_digest','commits'))


def check_upload_admission(active,state,requested_digest,free_bytes,upload_bytes):
 if active and requested_digest==active.get('package_digest'):return
 if active:
  if not state or state.get('schema')!='vwgm-release-finalization-state-v1' or state.get('status')!='complete' or not _same_identity(active,state.get('release',{})):
   raise ValueError('De actieve release mist een voltooide finalisatie; nieuwe upload geblokkeerd')
 if free_bytes-upload_bytes<MIN_FINALIZED_FREE_BYTES:
  raise RuntimeError('Na ontvangst blijft minder dan 36 GiB vrij')


def adopt_finalization_state(path,active,activated_at,*,now):
 path=Path(path)
 value={'schema':'vwgm-release-finalization-state-v1','status':'pending','release':active,
        'activated_at':activated_at,'adopted':True,
        'recorded_at':now.astimezone(timezone.utc).isoformat().replace('+00:00','Z')}
 if path.exists() or path.is_symlink():
  existing=jsonfile(path)
  if not _same_identity(existing.get('release',{}),active):raise ValueError('Finalisatiestatus hoort bij een andere release')
  return existing
 core.atomic_json(path,value);os.chmod(path,0o600);return value


def require_pending_finalization(state,active,activated_at):
 if (state.get('schema')!='vwgm-release-finalization-state-v1' or state.get('status')!='pending'
     or not _same_identity(state.get('release',{}),active)
     or _instant(state.get('activated_at'),'finalisatiestatus')!=_instant(activated_at,'activering')):
  raise ValueError('Finalisatie mist een passende pending-status voor de actieve release')
 return bool(state.get('adopted'))


def build_finalization_plan(context,proof,inventory):
 active=context.get('active');previous=context.get('previous')
 if not active or not previous or active['release_id']==previous['release_id']:
  raise ValueError('Bewaarset vereist huidige release plus exact één vorige release')
 if context.get('journal',{}).get('phase')!='active' or context['journal'].get('attempted')!=active['release_id']:
  raise ValueError('Productiejournal staat niet aantoonbaar op active')
 health=context.get('health',{})
 if health.get('release_id')!=active['release_id'] or health.get('three_services') is not True or health.get('shiny_cache_and_bootstrap') is not True:
  raise ValueError('Productie-health is niet volledig groen')
 proof_identity=_proof_release_identity(proof)
 if not _same_identity(proof_identity,active):raise ValueError('Ketenbewijs hoort bij een andere actieve release')
 activated=_instant(context['journal'].get('activated_at'),'activering')
 backup=_instant(proof.get('pull_proof',{}).get('backup',{}).get('created_at'),'back-up')
 created=_instant(proof.get('proof_created_at'),'ketenbewijs')
 if not activated<backup<=created:raise ValueError('Ketenbewijs is niet na de actieve release gemaakt')
 containers=inventory.get('containers')
 if not isinstance(containers,list):raise ValueError('Containerinventaris ontbreekt')
 for item in containers:
  if (set(item)!={'name','image','mount_sources'} or not re.fullmatch(r'[A-Za-z0-9_.-]{1,128}',str(item['name']))
      or not re.fullmatch(r'sha256:[0-9a-f]{64}',str(item['image'])) or not isinstance(item['mount_sources'],list)
      or any(not isinstance(source,str) or not source.startswith('/') for source in item['mount_sources'])):raise ValueError('Onbekende containerinventaris')
 host_mounts=inventory.get('host_mount_sources')
 if not isinstance(host_mounts,list) or any(not isinstance(path,str) or not path.startswith('/') for path in host_mounts):
  raise ValueError('Hostmountinventaris ontbreekt')
 keep_paths={active['path'],previous['path']};keep_digests={active['package_digest'],previous['package_digest']}
 objects=[]
 def overlaps(left,right):
  left=left.rstrip('/') or '/';right=right.rstrip('/') or '/'
  return left==right or left.startswith(right+'/') or right.startswith(left+'/')
 def candidate(kind,item,reason):
  path=item['path']
  for container in containers:
   if any(overlaps(source,path) for source in container['mount_sources']):
    raise ValueError('Kandidaat heeft een actieve verwijzing: '+path)
  if any(source==path or source.startswith(path.rstrip('/')+'/') for source in host_mounts):
   raise ValueError('Kandidaat heeft een actieve verwijzing: '+path)
  objects.append({'kind':kind,'path':path,'reason':reason,'bytes':item['bytes'],'fingerprint':item['fingerprint']})
 for item in context.get('sealed_packages',[]):
  if item['package_digest'] not in keep_digests:candidate('sealed_package',item,'niet actieve of vorige verzegelde release')
 for item in context.get('releases',[]):
  if item['path'] not in keep_paths:candidate('release',item,'ouder dan de ene behouden rollbackrelease')
 for item in context.get('staging',[]):candidate('staging',item,'onvoltooide beheerde ontvangststaging')
 for item in context.get('inbox',[]):
  if item['digest'] not in keep_digests:candidate('inbox_archive',item,'verzegeld uploadarchief zonder actieve herstelrol')
 queue_identity=inventory.get('queue_identity')
 if queue_identity and (any(item.get('package_digest')==queue_identity for item in context.get('sealed_packages',[]) if item['package_digest'] not in keep_digests)
                        or any(item.get('digest')==queue_identity for item in context.get('inbox',[]))):
  raise ValueError('Verwijderkandidaat heeft een actieve wachtrijverwijzing')
 cache_keys={'ID','Reclaimable','Mutable','Shared','Size','UsageCount','Parents','CreatedAt','LastUsedAt','Description','Type'}
 caches=inventory.get('build_cache')
 if not isinstance(caches,list):raise ValueError('BuildKit-cacheinventaris ontbreekt')
 for cache in caches:
  if (set(cache)!=cache_keys or not re.fullmatch(r'[a-z0-9]{6,128}',str(cache['ID'])) or not str(cache['Size']).isdigit()
      or type(cache['Reclaimable']) is not bool or type(cache['Mutable']) is not bool or type(cache['Shared']) is not bool
      or type(cache['UsageCount']) is not int or not isinstance(cache['Parents'],list)):
   raise ValueError('Onbekend BuildKit-cacheschema')
  if cache['Reclaimable'] is True and cache['Mutable'] is False and cache['Shared'] is False and cache['UsageCount']==0:
   objects.append({'kind':'buildkit_cache','id':cache['ID'],'reason':'expliciet reclaimable, niet mutable, niet gedeeld en ongebruikt','bytes':int(cache['Size'])})
 total=sum(item['bytes'] for item in objects)
 return {'schema':'vwgm-release-finalization-plan-v1','release':active,'proof_created_at':proof['proof_created_at'],
         'free_bytes_before':context['free_bytes'],'projected_free_bytes':context['free_bytes']+total,'objects':objects}


def apply_finalization_plan(plan,*,remove_path,command,free_bytes,record_progress=lambda item:None):
 if plan.get('schema')!='vwgm-release-finalization-plan-v1':raise ValueError('Onbekend finalisatieplan')
 for item in plan['objects']:
  if item['kind']=='buildkit_cache':
   command(['docker','buildx','prune','--force','--filter','id='+item['id'],'--filter','inuse=false'])
  else:remove_path(item)
  record_progress(item)
 return plan|{'free_bytes_after':free_bytes()}


def verify_finalization_result(plan,*,remaining_paths,remaining_cache_ids):
 for item in plan.get('objects',[]):
  if item['kind']=='buildkit_cache' and item['id'] in remaining_cache_ids:
   raise RuntimeError('Geplande BuildKit-cache bleef aanwezig: '+item['id'])
  if item['kind']!='buildkit_cache' and item['path'] in remaining_paths:
   raise RuntimeError('Gepland finalisatieobject bleef aanwezig: '+item['path'])


def release_identity(package):
 package=Path(package);manifest=core.verify(package)
 secure_file(package/'release.json')
 digest=manifest.get('gateway_package_sha256');commits=manifest.get('source_commits',{})
 if not re.fullmatch(r'[0-9a-f]{64}',str(digest)) or set(commits)!={'Meijendel','VWG_M','VWG_Project'}:
  raise ValueError('Release mist integrale pakketidentiteit')
 return {'release_id':manifest['release_id'],'package_digest':digest,
         'commits':{'Meijendel':commits['Meijendel'],'VWG_M':commits['VWG_M']}}


def current_release_identity(*,required=True):
 package=core.current(CONTROL/'production')
 if package is None:
  if required:raise ValueError('Geen actieve integrale release')
  return None
 if package.parent!=CONTROL/'production/releases':raise ValueError('Actieve release ligt buiten de beheerde releasemap')
 return release_identity(package)


def _tree_record(path,kind):
 path=Path(path);meta=path.lstat()
 if meta.st_uid!=0 or meta.st_gid!=0 or meta.st_mode&0o022 or stat.S_ISLNK(meta.st_mode):raise ValueError('Onveilig finalisatieobject: '+str(path))
 size=0
 if stat.S_ISREG(meta.st_mode):size=meta.st_size
 elif stat.S_ISDIR(meta.st_mode):
  for item in path.rglob('*'):
   info=item.lstat()
   if stat.S_ISLNK(info.st_mode) or info.st_uid!=0 or info.st_gid!=0 or info.st_mode&0o022:raise ValueError('Onveilig object in finalisatieboom: '+str(item))
   if stat.S_ISREG(info.st_mode):size+=info.st_size
 else:raise ValueError('Onbekend finalisatieobject: '+str(path))
 return {'path':str(path),'bytes':size,'fingerprint':[meta.st_dev,meta.st_ino,meta.st_ctime_ns],'kind':kind}


def _release_record(path):return release_identity(path)|_tree_record(path,'release')


def _sealed_record(path):
 if not re.fullmatch(r'[0-9a-f]{64}',path.name):raise ValueError('Onbekend object in verzegelde pakketopslag')
 secure_file(path/'sealed.json');sealed=jsonfile(path/'sealed.json')
 if sealed.get('sha256')!=path.name or not re.fullmatch(r'[0-9a-f]{40}',str(sealed.get('commit'))):raise ValueError('Verzegelde pakketidentiteit wijkt af')
 receipt,manifest=verify_release(path,sealed['commit'])
 return {'release_id':manifest['release_id'],'package_digest':path.name,
         'commits':{'Meijendel':receipt['commits']['Meijendel'],'VWG_M':receipt['commits']['VWG_M']}}|_tree_record(path,'sealed_package')


def collect_finalization_context():
 root=CONTROL/'production';active_path=core.current(root)
 if active_path is None or active_path.parent!=root/'releases':raise ValueError('Geen veilige actieve release')
 active=_release_record(active_path);journal=jsonfile(root/'journal.json');health=jsonfile(root/'health.json')
 if not journal.get('activated_at') and (FINALIZATION_STATE.exists() or FINALIZATION_STATE.is_symlink()):
  secure_file(FINALIZATION_STATE);adopted=jsonfile(FINALIZATION_STATE)
  if adopted.get('adopted') is True and adopted.get('status')=='pending' and _same_identity(adopted.get('release',{}),active):
   journal=journal|{'activated_at':adopted['activated_at']}
 previous_name=journal.get('previous')
 if not isinstance(previous_name,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,127}',previous_name):
  raise ValueError('Productiejournal mist de directe voorganger')
 previous_path=core.safe_path(root/'releases',previous_name)
 if previous_path.parent!=root/'releases' or previous_path==active_path:raise ValueError('Geen eenduidige vorige rollbackrelease')
 previous=_release_record(previous_path);releases=[]
 for path in (root/'releases').iterdir():
  if path.is_symlink() or not path.is_dir():raise ValueError('Onbekend object in releasemap')
  releases.append(_release_record(path))
 package_root=root_directory(CONTROL/'packages',0o700);sealed=[];staging=[]
 for path in package_root.iterdir():
  if path.name.startswith('.receive-'):staging.append(_tree_record(path,'staging'))
  else:sealed.append(_sealed_record(path))
 inbox=[];inbox_root=STATE/'integral-inbox'
 if inbox_root.exists():
  root_info=inbox_root.lstat()
  if stat.S_ISLNK(root_info.st_mode) or not stat.S_ISDIR(root_info.st_mode) or root_info.st_mode&0o022:
   raise ValueError('Onveilige integrale inboxroot')
  for path in inbox_root.iterdir():
   if not re.fullmatch(r'[0-9a-f]{40}\.tar\.gz',path.name):raise ValueError('Onbekend object in integrale inbox')
   item=_tree_record(path,'inbox_archive');item['digest']=core.sha(path);inbox.append(item)
 return {'active':active,'previous':previous,'journal':journal,'health':health,'sealed_packages':sealed,
         'releases':releases,'staging':staging,'inbox':inbox,'free_bytes':shutil.disk_usage(CONTROL).free}


def collect_finalization_inventory():
 identifiers=run(['docker','ps','-aq','--no-trunc'],capture_output=True,text=True).stdout.split();containers=[]
 for identifier in identifiers:
  value=json.loads(run(['docker','inspect',identifier],capture_output=True,text=True).stdout)[0]
  containers.append({'name':value['Name'].lstrip('/'),'image':value['Image'],
                     'mount_sources':[item['Source'] for item in value.get('Mounts',[]) if item.get('Source')]})
 queue_identity=None;active=QUEUE_CONFIG/'active.json'
 if active.exists() or active.is_symlink():secure_file(active);queue_identity=jsonfile(active).get('identity')
 output=run(['docker','buildx','du','--format=json'],capture_output=True,text=True).stdout
 mounts=[]
 for line in Path('/proc/self/mountinfo').read_text().splitlines():
  fields=line.split()
  if len(fields)<10 or '-' not in fields:raise ValueError('Onbekend hostmountschema')
  mounts.append(re.sub(r'\\([0-7]{3})',lambda match:chr(int(match.group(1),8)),fields[4]))
 return {'containers':containers,'host_mount_sources':sorted(set(mounts)),'queue_identity':queue_identity,
         'build_cache':[json.loads(line) for line in output.splitlines() if line.strip()]}


def _proof_module():
 secure_file(PROOF_VALIDATOR);spec=importlib.util.spec_from_file_location('backup_chain_proof',PROOF_VALIDATOR)
 module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module


def select_current_chain_proof(matches,*,now):
 eligible=[]
 for value,digest in matches:
  created=_instant(value['proof_created_at'],'bewijsaanmaak')
  protected_until=_instant(value['snapshot_status']['protected_until'],'beschermingseinde')
  if now-created<=timedelta(hours=30) and protected_until>now:eligible.append((value,digest))
 if not eligible:raise ValueError('Geen actueel en nog beschermd ketenbewijs')
 return max(eligible,key=lambda item:_instant(item[0]['proof_created_at'],'bewijsaanmaak'))


def matching_chain_proof(identity,activated_at,*,now):
 module=_proof_module();root_directory(CHAIN_RECEIPTS,0o700);matches=[]
 for path in CHAIN_RECEIPTS.iterdir():
  secure_file(path);value=module.validate_chain_proof(module.parse_json_object(path.read_bytes()),now=now,supported_versions=SUPPORTED_SNAPSHOT_VERSIONS)
  if _same_identity(_proof_release_identity(value),identity) and _instant(value['pull_proof']['backup']['created_at'],'back-up')>_instant(activated_at,'activering'):
   matches.append((value,core.sha(path)))
 if not matches:raise ValueError('Geen geldig ketenbewijs na activering voor deze release')
 return select_current_chain_proof(matches,now=now)


def _remove_planned_path(item):
 path=Path(item['path']);allowed={'sealed_package':CONTROL/'packages','staging':CONTROL/'packages','release':CONTROL/'production/releases','inbox_archive':STATE/'integral-inbox'}
 parent=allowed.get(item['kind'])
 if parent is None or path.parent!=parent:raise ValueError('Finalisatiepad ligt buiten de vaste beheerroot')
 parent_info=parent.lstat()
 if stat.S_ISLNK(parent_info.st_mode) or not stat.S_ISDIR(parent_info.st_mode) or parent_info.st_mode&0o022:
  raise ValueError('Onveilige beheerroot voor finalisatie')
 parent_fd=os.open(parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
 try:info=os.stat(path.name,dir_fd=parent_fd,follow_symlinks=False)
 finally:os.close(parent_fd)
 if [info.st_dev,info.st_ino,info.st_ctime_ns]!=item['fingerprint'] or stat.S_ISLNK(info.st_mode):raise ValueError('Finalisatieobject veranderde sinds het plan')
 inventory=collect_finalization_inventory()
 sources=[source for container in inventory['containers'] for source in container['mount_sources']]
 if any(source==str(path) or source.startswith(str(path)+'/') or str(path).startswith(source.rstrip('/')+'/') for source in sources):raise ValueError('Finalisatieobject kreeg een actieve mount')
 if any(source==str(path) or source.startswith(str(path)+'/') for source in inventory['host_mount_sources']):raise ValueError('Finalisatieobject kreeg een actieve hostmount')
 if stat.S_ISDIR(info.st_mode):shutil.rmtree(path)
 elif stat.S_ISREG(info.st_mode):
  parent_fd=os.open(parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
  try:os.unlink(path.name,dir_fd=parent_fd)
  finally:os.close(parent_fd)
 else:raise ValueError('Finalisatieobject is geen reguliere map of bestand')


def record_pending_finalization(*,adopted=False):
 root=CONTROL/'production';identity=current_release_identity();journal=jsonfile(root/'journal.json');activated=journal.get('activated_at')
 if not activated:raise ValueError('Actieve release mist activeringstijd')
 value={'schema':'vwgm-release-finalization-state-v1','status':'pending','release':identity,'activated_at':activated,
        'adopted':adopted,'recorded_at':datetime.now(timezone.utc).isoformat().replace('+00:00','Z')}
 secret_json(FINALIZATION_STATE,value);return value


def verify_live_finalization_context(context):
 identity=context['active'];package=Path(identity['path']);manifest=jsonfile(package/'release.json')
 commits=manifest.get('source_commits',{})
 if any(commits.get(name)!=identity['commits'][name] for name in ('Meijendel','VWG_M')):
  raise ValueError('Actieve releasemanifest en finalisatie-identiteit verschillen')
 for name in ('Meijendel','VWG_M'):
  path=STATE/(name+'.commit')
  if path.is_symlink() or path.read_text().strip()!=commits[name]:raise ValueError('Actueel VPS-statebestand wijkt af: '+name)
 h=LinuxHooks(jsonfile(CONTROL/'production/private/settings.json'));h.health(package)
 refreshed=collect_finalization_context()
 if not _same_identity(refreshed['active'],identity):raise ValueError('Actieve release wijzigde tijdens de rooktest')
 return refreshed


def _write_finalization_audit(status,identity,digest,**fields):
 now=datetime.now(timezone.utc);value={'schema':'vwgm-release-finalization-audit-v1','status':status,
  'recorded_at':now.isoformat().replace('+00:00','Z'),'release':identity,'package_digest':digest}|fields
 root_directory(FINALIZATION_AUDIT,0o700)
 name=now.strftime('%Y%m%dT%H%M%S.%fZ')+'--'+digest[:16]+'.json'
 secret_json(FINALIZATION_AUDIT/name,value);return value


def plan_current_finalization(commit,digest):
 context=verify_live_finalization_context(collect_finalization_context());identity=context['active']
 if identity['commits']['Meijendel']!=commit or identity['package_digest']!=digest:raise ValueError('Finalisatie hoort niet bij de actieve release')
 secure_file(FINALIZATION_STATE);state=jsonfile(FINALIZATION_STATE)
 require_pending_finalization(state,identity,context['journal']['activated_at'])
 proof,proof_digest=matching_chain_proof(identity,context['journal']['activated_at'],now=datetime.now(timezone.utc))
 plan=build_finalization_plan(context,proof,collect_finalization_inventory())|{'proof_sha256':proof_digest}
 secret_json(FINALIZATION_PLAN,plan)
 _write_finalization_audit('planned',identity,digest,proof_sha256=proof_digest,plan=plan)
 return plan


def finalize_current(commit,digest,start_mutation):
 completed=[];identity={'release_id':'unknown','package_digest':digest,'commits':{}}
 try:
  context=verify_live_finalization_context(collect_finalization_context());identity=context['active']
  if identity['commits']['Meijendel']!=commit or identity['package_digest']!=digest:raise ValueError('Finalisatie hoort niet bij de actieve release')
  secure_file(FINALIZATION_STATE);state=jsonfile(FINALIZATION_STATE)
  adopted=require_pending_finalization(state,identity,context['journal']['activated_at'])
  proof,proof_digest=matching_chain_proof(identity,context['journal']['activated_at'],now=datetime.now(timezone.utc))
  expected=build_finalization_plan(context,proof,collect_finalization_inventory())|{'proof_sha256':proof_digest}
  secure_file(FINALIZATION_PLAN);plan=jsonfile(FINALIZATION_PLAN)
  if plan!=expected:raise ValueError('Actuele finalisatie-inventaris wijkt af van de beheerde dry-run')
  start_mutation()
  result=apply_finalization_plan(plan,remove_path=_remove_planned_path,command=lambda args:run(args),free_bytes=lambda:shutil.disk_usage(CONTROL).free,record_progress=lambda item:completed.append(item))
  remaining=collect_finalization_inventory();remaining_paths={item['path'] for group in ('sealed_packages','releases','staging','inbox') for item in collect_finalization_context().get(group,[])}
  verify_finalization_result(plan,remaining_paths=remaining_paths,remaining_cache_ids={item['ID'] for item in remaining['build_cache']})
  if result['free_bytes_after']<MIN_FINALIZED_FREE_BYTES:raise RuntimeError('Na finalisatie is minder dan 36 GiB vrij')
  audit=_write_finalization_audit('complete',identity,digest,proof_sha256=proof_digest,plan=plan,completed=completed,free_bytes_after=result['free_bytes_after'])
  secret_json(FINALIZATION_STATE,{'schema':'vwgm-release-finalization-state-v1','status':'complete','release':identity,'activated_at':context['journal']['activated_at'],'proof_created_at':proof['proof_created_at'],'completed_at':audit['recorded_at'],'adopted':adopted})
  FINALIZATION_PLAN.unlink()
  return audit
 except Exception as error:
  _write_finalization_audit('failed' if completed else 'blocked',identity,digest,completed=completed,error=type(error).__name__+': '+str(error))
  if completed:
   secret_json(FINALIZATION_STATE,{'schema':'vwgm-release-finalization-state-v1','status':'failed','release':identity,'activated_at':context['journal']['activated_at'],'failed_at':datetime.now(timezone.utc).isoformat().replace('+00:00','Z')})
  raise

def make_readable(package):
 # This payload has ecological source/code only; private CMS/env/backups live elsewhere.
 for p in [package,*package.rglob('*')]:
  if p.is_symlink():raise ValueError('Symlink in pakket')
  os.chmod(p,0o755 if p.is_dir() else 0o644)

def copy_payload(source,target):
 shutil.copytree(source,target,copy_function=os.link)
 # The mutable control file must never be overwritten through its hard link.
 for name in ('release.json','www/release-config.json'):
  data=(target/name).read_bytes();(target/name).unlink();(target/name).write_bytes(data)

def set_package_id(package,rid,bootstrap=None):
 m=jsonfile(package/'release.json')
 if bootstrap:
  target=package/m['bootstrap']['root']
  shutil.rmtree(target);shutil.copytree(bootstrap,target)
  b=jsonfile(target/'manifest.json');m['bootstrap'].update(html_sha256=b['html_sha256'],manifest_sha256=core.sha(target/'manifest.json'))
 m['release_id']=rid
 public={k:m[k] for k in ('schema','release_id','mode','year_from','year_to','source_hash','presentation_approved','official_data_validated')}
 for name in ('bootstrap','group_index'):
  if name in m:public[name]=m[name]|dict(root=m[name]['root'].removeprefix('www/'))
 core.atomic_json(package/'www/release-config.json',public)
 m['files']={str(p.relative_to(package)):core.sha(p) for p in sorted(package.rglob('*')) if p.is_file() and p!=package/'release.json'}
 core.atomic_json(package/'release.json',m);make_readable(package);core.verify(package)

def initialize_settings(commit,trial):
 s=layout(commit,trial);root=root_directory(s['root']);private=root_directory(root/'private',0o700);runtime=root_directory(root/'runtime',0o755)
 values=env_file('/etc/vwgm/vwg-m-linux-app.env');url=urllib.parse.urlsplit(values['DATABASE_URL'].replace('postgresql+psycopg://','postgresql://'))
 if url.path!='/vwg':raise ValueError('Onbekende productie-CMS-database')
 s.update(website_env=values,media_root=str(BASE/'vwg-m-linux-app/app/static/uploads'),caddy_source=Path('/etc/caddy/Caddyfile').read_text(),original_shiny=inspect_container('shiny_meijendel'))
 mysql_spec=inspect_container('meijendel-mysql')
 mysql_env=dict(item.split('=',1) for item in mysql_spec['Config']['Env'])
 if mysql_env.get('MYSQL_DATABASE') not in ('Meijendel','meijendel'):raise ValueError('Onbekend productieschema')
 s['mysql_database']=mysql_env['MYSQL_DATABASE']
 s['mysql_image']=mysql_spec['Image'];s['shiny_image']=s['original_shiny']['Image']
 for image in (s['mysql_image'],s['shiny_image']):
  if not re.fullmatch('sha256:[0-9a-f]{64}',image):raise ValueError('Exacte actieve image-ID vereist')
 if trial:
  import secrets
  password=secrets.token_urlsafe(32);s['mysql_password']=password
  values=values|dict(DATABASE_URL=urllib.parse.urlunsplit((url.scheme,url.netloc,'/'+s['database'],url.query,'')),MEIJENDEL_MYSQL_HOST='127.0.0.1',MEIJENDEL_MYSQL_PORT=str(s['ports']['mysql']),MEIJENDEL_MYSQL_DATABASE=s['mysql_database'],MEIJENDEL_MYSQL_USER='integral_reader',MEIJENDEL_MYSQL_PASSWORD=password,MEIJENDEL_MYSQL_SOCKET='',VWG_EMAIL_DELIVERY_DISABLED='1')
  s['website_env']=values
 h=LinuxHooks(s);s['pg_owner']=h.pgsql("SELECT pg_get_userbyid(datdba) FROM pg_database WHERE datname='vwg';",'postgres')
 for field in ('uid','gid'):s['shiny_'+field]=int(run(['docker','run','--rm','--network=none','--entrypoint','id',s['shiny_image'],'-'+field[0],'shiny'],capture_output=True,text=True).stdout.strip())
 if trial:
  media=root/'runtime/media';h.capture_files(s['media_root'],private/'initial-media.tar');h.unpack_files(private/'initial-media.tar',media)
  s['media_root']=str(media)
  s['website_env']['VWG_UPLOAD_QUARANTINE_DIR']=str(runtime/'quarantine')
  quarantine=runtime/'quarantine';quarantine.mkdir(mode=0o750);os.chown(quarantine,33,33)
 s['website_data']=str(runtime/'website-data') if trial else str(BASE/'vwg-m-linux-app/app/data')
 if trial:
  h.capture_files(BASE/'vwg-m-linux-app/app/data',private/'initial-data.tar');h.unpack_files(private/'initial-data.tar',s['website_data'])
 secret_json(private/'settings.json',s);return s

def check_initial_baseline(h,a,b,m):
 if (h.root/'journal.json').exists():raise ValueError('Deze proef heeft al een activering; geen beginhervatting')
 if core.current(h.root)!=a or (h.root/'trial.marker').read_text().strip()!=h.s['commit']:raise ValueError('Geen oorspronkelijke basisrelease')
 if jsonfile(h.private/'ownership.json').get('database') is not True:raise ValueError('Geen eigen voltooide CMS-kopie')
 for package in (a,b):
  stored=core.verify(package)
  if stored['release_id']!=package.name or stored['mode']!='local_rehearsal' or any(stored[k]!=m[k] for k in ('source_hash','year_from','year_to')):raise ValueError('Andere bewaarde proefbron')
 if h.sql('SELECT value FROM Meijendel._release_probe;')!=a.name or h.pgsql('SELECT value FROM app._release_probe;')!=a.name:raise ValueError('Proefdatabases zijn geen beginversie A')
 if h.sql('SELECT MAX(jaar) FROM Meijendel.territoria;')!=str(m['year_to']):raise ValueError('Proefjaargrens wijkt af')
 if (Path(h.s['website_data'])/'_integral_release_probe').read_text().strip()!=a.name:raise ValueError('Appbestanden zijn geen beginversie A')


def prepare_trial(commit,base,m):
 root=root_directory(layout(commit,True)['root']);marker=root/'trial.marker'
 if marker.exists():
  secure_file(root/'private/settings.json');s=jsonfile(root/'private/settings.json');h=LinuxHooks(s)
  a=root/'releases'/('trial-A-'+commit[:12]);b=root/'releases'/('trial-B-'+commit[:12])
  check_initial_baseline(h,a,b,m)
  h.stop();h.bind_trial_mysql();h.start(a);h.health(a);h.resumed_initial_baseline=True
  return h,a,b
 marker.write_text(commit+'\n');os.chmod(marker,0o600);root_directory(root/'private',0o700)
 secret_json(root/'private/ownership.json',dict(database=False))
 s=initialize_settings(commit,True);h=LinuxHooks(s)
 self_env=h.private/'mysql.env';write_env(self_env,dict(MYSQL_ROOT_PASSWORD=s['mysql_password'],MYSQL_DATABASE='Meijendel'),systemd=False)
 h.logged(['docker','network','create','--internal',s['network']])
 data=h.private/'mysql';data.mkdir();os.chown(data,1999,1999)
 h.logged(['docker','run','-d','--name',s['mysql'],'--label','vwgm.integral.commit='+commit,'--network',s['network'],'--restart=no','--memory=768m','--cpus=0.75','--env-file',self_env,'--mount',f'type=bind,src={data},dst=/var/lib/mysql',s['mysql_image'],'--local-infile=0','--mysqlx=0','--skip-log-bin','--innodb-buffer-pool-size=134217728','--innodb-redo-log-capacity=536870912'])
 for _ in range(180):
  try:h.sql('SELECT 1;');break
  except Exception:time.sleep(1)
 else:raise RuntimeError('Proef-MySQL start niet')
 releases=root/'releases';releases.mkdir(exist_ok=True);a=releases/('trial-A-'+commit[:12]);b=releases/('trial-B-'+commit[:12])
 copy_payload(base/'payload',b);set_package_id(b,b.name)
 copy_payload(b,a);set_package_id(a,a.name,base/'baseline-bootstrap')
 h.import_mysql(a/m['mysql']['source'],reset=True)
 # Read only the existing production-owned objects, including the historical table.
 names=h.sql("SELECT table_name FROM information_schema.tables WHERE table_schema='Meijendel';",container='meijendel-mysql').splitlines();owned=owned_objects(names)
 with (h.private/'initial_objects.sql').open('wb') as out,h.log.open('ab') as err:run(docker_mysql('meijendel-mysql','mysqldump',('--single-transaction','--no-tablespaces','--set-gtid-purged=OFF',s['mysql_database'],*owned)),stdout=out,stderr=err)
 h.import_mysql(h.private/'initial_objects.sql')
 h.sql("CREATE USER 'integral_reader'@'%' IDENTIFIED BY '"+s['mysql_password']+"';GRANT SELECT ON Meijendel.* TO 'integral_reader'@'%';CREATE TABLE Meijendel._release_probe(id int primary key,value varchar(100));INSERT INTO Meijendel._release_probe VALUES(1,'"+a.name+"');")
 with (h.private/'initial_cms.dump').open('wb') as out:h.pg(['pg_dump','--format=custom','vwg'],stdout=out)
 h.pg(['createdb','--template=template0','--owner='+s['pg_owner'],s['database']],stdout=subprocess.DEVNULL)
 secret_json(h.private/'ownership.json',dict(database=True))
 with (h.private/'initial_cms.dump').open('rb') as src,h.log.open('ab') as log:h.pg(['pg_restore','--exit-on-error','--dbname='+s['database']],stdin=src,stdout=log,stderr=log)
 (Path(s['website_data'])/'_integral_release_probe').write_text(a.name+'\n')
 h.pgsql("CREATE TABLE app._release_probe(id int primary key,value text);INSERT INTO app._release_probe VALUES(1,'"+a.name+"');")
 core.set_current(root,a);h.bind_trial_mysql();h.start(a);h.health(a)
 return h,a,b


def exercise_trial(commit,base,m,digest):
 before=production_identity();h,a,b=prepare_trial(commit,base,m)
 evidence=dict(schema='meijendel-integral-linux-proof-v1',commit=commit,package_sha256=digest,source_hash=m['source_hash'],year_from=m['year_from'],year_to=m['year_to'],production_before=before,platform=sys.platform,images={'mysql':h.s['mysql_image'],'shiny':h.s['shiny_image']},resumed_initial_baseline=getattr(h,'resumed_initial_baseline',False))
 core.activate(h.root,b,h);evidence['activation']=jsonfile(h.root/'journal.json');evidence['candidate_health']=jsonfile(h.root/'health.json')
 def partial(package):
  rid=jsonfile(package/'release.json')['release_id'];(Path(h.s['website_data'])/'_integral_release_probe').write_text(rid+'\n');h.sql("UPDATE Meijendel._release_probe SET value='"+rid+"';");h.pgsql("UPDATE app._release_probe SET value='"+rid+"';")
 h.apply=partial;h.fail_health=True
 try:core.activate(h.root,a,h)
 except RuntimeError as e:
  if 'Opzettelijke Linux-healthfout' not in str(e):raise
 else:raise RuntimeError('Bewuste fout niet opgetreden')
 evidence['automatic_recovery']=jsonfile(h.root/'journal.json');evidence['recovered_health']=jsonfile(h.root/'health.json')
 core.rollback(h.root,h);evidence['explicit_rollback']=jsonfile(h.root/'journal.json');evidence['final_health']=jsonfile(h.root/'health.json');evidence['databases_equal_to_backups']=True;evidence['mutable_files_equal_to_backups']=True
 h.stop();evidence['production_after']=production_identity()
 if before!=evidence['production_after']:raise RuntimeError('Productie-identiteit is tijdens de proef veranderd')
 evidence['success']=True
 target=root_directory(CONTROL/'evidence',0o700);secret_json(target/(commit+'.json'),evidence)
 return evidence


def cleanup_trial(commit):
 s=layout(commit,True);root=Path(s['root']);marker=root/'trial.marker'
 if not marker.exists() or marker.is_symlink() or marker.read_text().strip()!=commit:raise ValueError('Geen eigen proefmarker; niets verwijderd')
 settings=jsonfile(root/'private/settings.json') if (root/'private/settings.json').exists() else s
 h=LinuxHooks(settings);h.stop()
 for name in (s['mysql'],s['shiny']):
  q=subprocess.run(['docker','inspect',name],capture_output=True,text=True)
  if q.returncode:
   continue
  value=json.loads(q.stdout)[0]
  if value['Config']['Labels'].get('vwgm.integral.commit')!=commit:raise ValueError('Container hoort niet bij deze proef')
  h.logged(['docker','rm','-f',name])
 if jsonfile(root/'private/ownership.json').get('database'):
  h.pgsql("SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname='"+s['database']+"';",'postgres');h.pg(['dropdb','--if-exists',s['database']],stdout=subprocess.DEVNULL)
 q=subprocess.run(['docker','network','inspect',s['network']],capture_output=True)
 if q.returncode==0:h.logged(['docker','network','rm',s['network']])
 # Exact task root, no source/production data. Evidence was saved independently.
 shutil.rmtree(root)


def legacy_baseline(h):
 root=h.root;current=core.current(root)
 if current:return current
 rid='legacy-'+(STATE/'Meijendel.commit').read_text().strip()[:12];path=root/'releases'/rid;path.mkdir(parents=True,mode=0o700)
 secret_json(path/'legacy.json',{'shiny':h.s['original_shiny']})
 m=dict(schema='meijendel-integral-release-v1',release_id=rid,mode='production',year_from=1958,year_to=int(h.sql('SELECT MAX(jaar) FROM Meijendel.territoria;')),source_hash=core.sha(core.existing_sql(BASE/'data')),official_data_validated=True,presentation_approved=False,components=['website','dashboard','shiny','mysql','cms'],legacy=True,files={'legacy.json':core.sha(path/'legacy.json')})
 core.atomic_json(path/'release.json',m);core.set_current(root,path);return path


def phase_commits(stage,marker,receipt):
 return marker['production_commits'] if stage=='apply' else {n:receipt['commits'][n] for n in ('Meijendel','VWG_M')}


def verify_production_intent(receipt,manifest):
 if receipt.get('intent')!='production' or receipt.get('canonical_export_validated') is not True or manifest['mode']!='production' or not manifest['official_data_validated']:
  raise ValueError('Geen expliciete gevalideerde productierelease')


def check_production_release(stage,base,receipt,m):
 verify_production_intent(receipt,m)
 secure_file(base/'preflight.json')
 marker=jsonfile(base/'preflight.json')
 if marker.get('commits')!=receipt['commits']:raise ValueError('Geen passende gecontroleerde preflight')
 expected_commits=phase_commits(stage,marker,receipt)
 for name,expected in expected_commits.items():
  if (STATE/(name+'.commit')).read_text().strip()!=expected:raise ValueError('Productiecommit past niet bij deze fase')


NDFF_INDEX_MAP = {
 'ndff_dagvlinders': ('vlinders_waarneming','Dagvlinders',129238),
 'ndff_nachtvlinders': ('vlinders_waarneming','Nachtvlinders',72978),
 'ndff_microvlinders': ('vlinders_waarneming','Microvlinders',22849),
 'ndff_libellen': ('libellen_waarneming','Libellen',32325),
}
NDFF_PACKAGE = '5f132a2411e68860f7c1a9c2c069a5f5d79ebd2b7b415e38bd48dd69e0cb8c9b'

def ndff_checksums(h):
 tables = sorted((*NDFF_INDEX_MAP, 'ndff_open_waarneming', 'ndff_open_waarneming_register'))
 qualified = ','.join('Meijendel.'+name for name in tables)
 rows = h.sql('CHECKSUM TABLE '+qualified+' EXTENDED;').splitlines()
 if len(rows) != len(tables) or any(not re.fullmatch(r'(?:Meijendel|meijendel)\.[a-z_]+\t[0-9]+', row) for row in rows):
  raise ValueError('Onvolledige NDFF-livecontrolesommen')
 return sorted(rows)

def check_ndff_transition(h, base, unknown):
 if base.name != NDFF_PACKAGE or unknown != set(NDFF_INDEX_MAP):
  raise ValueError('Niet-gedekte productieobjecten: '+','.join(sorted(unknown)))
 proof_path = base/'ndff-transition.json'
 secure_file(proof_path)
 proof = jsonfile(proof_path)
 if (proof.get('archive_sha256') != NDFF_PACKAGE or not proof.get('full_row_parity')
     or proof.get('checksums') != ndff_checksums(h)):
  raise ValueError('VPS-data wijkt af van het vastgelegde NDFF-bewijs')
 print('NDFF_LIVE_PROOF_OK 257390',flush=True)
 return True

def check_ndff_import(h):
 for source,group,count in NDFF_INDEX_MAP.values():
  linked = h.sql(f"SELECT COUNT(*) FROM Meijendel.{source} o JOIN Meijendel.ndff_open_waarneming_register r USING(waarneming_id) WHERE o.soortgroep_raw='{group}' AND r.opslag_tabel='{source}' AND o.identiteit_sha256=r.identiteit_sha256;")
  if linked != str(count):
   raise RuntimeError('NDFF-registerkoppeling na import wijkt af: '+group)
 defined = set(h.sql("SELECT table_name FROM information_schema.tables WHERE table_schema='Meijendel';").splitlines())
 if defined.intersection(NDFF_INDEX_MAP):
  raise RuntimeError('Vervallen NDFF-index komt nog voor na import')
 print('NDFF_IMPORT_OK 257390',flush=True)


WEBSITE_BINDING=Path('/etc/systemd/system/vwg-m-linux-app.service.d/50-integral.conf')


def rebind_presentation_file(path,previous,current):
 secure_file(path)
 data=path.read_bytes()
 before=re.compile(re.escape(os.fsencode(previous))+rb'(?=[/\"\s]|$)')
 after=re.compile(re.escape(os.fsencode(current))+rb'(?=[/\"\s]|$)')
 updated,count=before.subn(lambda _:os.fsencode(current),data)
 if count==0 and not after.search(data):
  raise ValueError('Onbekende websitebinding: '+str(path))
 if updated==data:return
 with tempfile.NamedTemporaryFile(dir=path.parent,prefix='.'+path.name+'-',delete=False) as handle:
  replacement=Path(handle.name)
  try:
   os.fchmod(handle.fileno(),stat.S_IMODE(path.stat().st_mode))
   handle.write(updated);handle.flush();os.fsync(handle.fileno())
   replacement.replace(path)
  finally:
   replacement.unlink(missing_ok=True)


def switch_presentation_consumers(h,previous,current):
 # PostgreSQL, MySQL, Caddy and the redirecting dashboard service keep running.
 binding=current/'website/app/data'
 data=Path(h.s['website_data']).resolve()
 if binding.is_symlink():
  if binding.resolve()!=data:raise ValueError('Verkeerde gedeelde app/data-binding')
 else:
  binding.symlink_to(data,target_is_directory=True)
 rebind_presentation_file(WEBSITE_BINDING,previous,current)
 rebind_presentation_file(h.private/'website.env',previous,current)
 h.logged(['systemctl','daemon-reload'])
 h.logged(['systemctl','restart','vwg-m-linux-app'])
 probe=subprocess.run(['docker','inspect','--format','{{.State.Running}}',h.s['shiny']],capture_output=True,text=True)
 if probe.returncode==0 and probe.stdout.strip()=='true':h.logged(['docker','stop',h.s['shiny']])
 h.s['commit']=jsonfile(current/'release.json')['source_commits']['Meijendel']
 manifest=jsonfile(current/'release.json')
 h.start_shiny(current,manifest)
 h.health(current)
 shiny_body,_,_=h.get(urllib.parse.urljoin(h.shiny_url(),'shiny_meijendel/'))
 if 'group_index' in manifest:
  frames=[]
  class Frames(HTMLParser):
   def handle_starttag(self,tag,attrs):
    values=dict(attrs)
    if tag=='iframe' and values.get('title')=='Aantalsindex ecologische groepen':
     frames.append(values.get('srcdoc','').encode())
  Frames().feed(shiny_body.decode())
  expected=manifest['group_index']['html_sha256']
  if len(frames)!=1 or expected not in {hashlib.sha256(frames[0]+suffix).hexdigest() for suffix in (b'',b'\n')}:
   raise RuntimeError('Shiny toont een andere aantalsindex')
 for url in ('https://www.vwg-m.nl/welkom/index.asp','https://app.vwg-m.nl/bmp_meijendel_index.html',
             'https://www.vwg-m.nl/shiny_meijendel/'):
  try:
   _,status,_=h.get(url)
  except urllib.error.HTTPError as error:
   status=error.code
  if status not in ({200} if 'welkom' in url else {401,403}):
   raise RuntimeError('Publieke rooktest mislukt: '+url+' '+str(status))


def activate_presentation(root,old,new,h,latch,record=None):
 journal=dict(kind='presentation',previous=old.name,attempted=new.name,phase='presentation_switch')
 core.atomic_json(root/'journal.json',journal)
 latch()
 try:
  core.set_current(root,new)
  switch_presentation_consumers(h,old,new)
  if record:record(new)
 except BaseException:
  try:
   core.set_current(root,old)
   switch_presentation_consumers(h,new,old)
   if record:record(old)
  except BaseException:
   core.atomic_json(root/'journal.json',journal|dict(phase='recovery_failed'))
   raise
  core.atomic_json(root/'journal.json',journal|dict(phase='restored'))
  latch(False)
  raise
 core.atomic_json(root/'journal.json',journal|dict(phase='active',activated_at=datetime.now(timezone.utc).isoformat().replace('+00:00','Z')))


def record_production_commits(package):
 commits=jsonfile(package/'release.json')['source_commits']
 for name in ('Meijendel','VWG_M'):
  path=STATE/(name+'.commit');temp=path.with_name(path.name+'.next')
  temp.write_text(commits[name]+'\n');temp.replace(path)


def component_ledger(h):
 statement="SELECT coalesce(json_object_agg(filename,sha256),'{}') FROM app.schema_migrations"
 return json.loads(h.pgsql(statement))


def component_migrations(h,package,names):
 if not names:return {}
 catalogue=INSTALL/'integral_migrations.json'
 secure_file(catalogue)
 approved=jsonfile(catalogue)['files']
 ledger=component_ledger(h)
 highest=max((int(name.split('_',1)[0]) for name in ledger
              if COMPONENT_SQL.fullmatch('website/sql/'+name)),default=0)
 result={}
 for relative in names:
  source=core.safe_path(package,'website/'+relative)
  digest=core.sha(source)
  approved_migration(relative,digest,approved)
  number=int(source.name.split('_',1)[0])
  if source.name in ledger or number<=highest:
   raise ValueError('Migratie is al geregistreerd of heeft een lager volgnummer: '+source.name)
  highest=number
  result[source.name]=(digest,component_migration_statement(source.read_bytes()))
 return result


def apply_component_migrations(h,migrations):
 args=['psql','-X','--single-transaction','-v','ON_ERROR_STOP=1','-d',h.db,
       '-c','LOCK TABLE app.schema_migrations IN EXCLUSIVE MODE']
 for name,(digest,statement) in migrations.items():
  if not COMPONENT_SQL.fullmatch('website/sql/'+name) or not COMPONENT_HASH.fullmatch(digest):
   raise ValueError('Ongeldige migratie-identiteit vóór PostgreSQL-transactie')
  number=int(name.split('_',1)[0])
  order_guard=("DO $guard$ BEGIN IF EXISTS (SELECT 1 FROM app.schema_migrations "
               "WHERE CASE WHEN filename ~ '^[0-9]{1,4}_' THEN split_part(filename,'_',1)::int END >= "
               +str(number)+") THEN RAISE EXCEPTION 'PostgreSQL-migratiestand gewijzigd'; END IF; END; $guard$")
  args.extend(('-c',order_guard,'-c',statement,'-c',"INSERT INTO app.schema_migrations(filename,sha256) VALUES('"+name+"','"+digest+"')"))
 with h.log.open('ab') as log:h.pg(args,stdout=log,stderr=log)
 ledger=component_ledger(h)
 if any(ledger.get(name)!=digest for name,(digest,_) in migrations.items()):
  raise RuntimeError('PostgreSQL-migraties zijn niet aantoonbaar geregistreerd')


def restore_component_pg(h,archive):
 # The data and database settings/rights are taken from the same local dump.
 with archive.open('rb') as source,h.log.open('ab') as log:
  h.pg(['pg_restore','--create','--clean','--if-exists','--exit-on-error','--dbname=postgres'],
       stdin=source,stdout=log,stderr=log)


COMPONENT_FENCE = 'vwgm_deploy_rollback'


def fence_component_traffic(h):
 h.logged(['nft','-f','-'],input=(
  'create table inet '+COMPONENT_FENCE+'\n'
  'add chain inet '+COMPONENT_FENCE+' input { type filter hook input priority -10; policy accept; }\n'
  'add rule inet '+COMPONENT_FENCE+' input iifname != "lo" tcp dport { 80, 443 } reject with tcp reset\n'
  'add rule inet '+COMPONENT_FENCE+' input iifname != "lo" udp dport 443 drop\n').encode())


def activate_website_component(root,old,new,h,latch,names):
 migrations=component_migrations(h,new,names)
 if not migrations:
  return activate_presentation(root,old,new,h,latch,record_production_commits)
 journal_path=root/'journal.json'
 prior_journal=jsonfile(journal_path)
 journal=dict(kind='website_component',previous=old.name,attempted=new.name,phase='preparing')
 # Keep the exact PostgreSQL fallback in the closed runtime directory.
 backup=root_directory(h.private/'website-component-rollback'/new.name,0o700)
 archive=backup/'cms.dump'
 if archive.exists() or archive.is_symlink():
  raise ValueError('Er bestaat al een PostgreSQL-terugval voor deze component')
 fence=False;app_stopped=False;pg_changed=False;switched=False
 core.atomic_json(journal_path,journal)
 latch()
 try:
  fence_component_traffic(h);fence=True
  h.stop_production_writers()
  app_stopped=True
  h.logged(['systemctl','stop','vwg-m-linux-app'])
  if h.pgsql("SELECT count(*) FROM pg_stat_activity WHERE datname=current_database() AND pid<>pg_backend_pid()")!='0':
   raise ValueError('Er is nog een andere PostgreSQL-sessie actief')
  migrations=component_migrations(h,new,names)
  state=h.database_metadata()
  fingerprint=h.pg_fingerprint()
  if shutil.disk_usage(backup).free < max(GIB,2*int(h.pgsql('SELECT pg_database_size(current_database())'))):
   raise ValueError('Onvoldoende ruimte voor de PostgreSQL-terugval')
  with archive.open('xb') as destination,h.log.open('ab') as log:
   h.pg(['pg_dump','--format=custom','--create','--dbname='+h.db],stdout=destination,stderr=log)
   destination.flush();os.fsync(destination.fileno())
  with archive.open('rb') as source,h.log.open('ab') as log:
   h.pg(['pg_restore','--list'],stdin=source,stdout=log,stderr=log)
  proof=dict(sha256=core.sha(archive),database=state,tables=fingerprint)
  secret_json(backup/'postgresql.json',proof)
  core.atomic_json(journal_path,journal|dict(phase='website_switch',postgresql_backup=str(backup),timers=h.timers))
  pg_changed=True
  apply_component_migrations(h,migrations)
  switched=True
  core.set_current(root,new)
  switch_presentation_consumers(h,old,new)
  record_production_commits(new)
  core.atomic_json(journal_path,journal|dict(phase='active',postgresql_backup=str(backup),
             activated_at=datetime.now(timezone.utc).isoformat().replace('+00:00','Z')))
 except BaseException:
  try:
   if pg_changed:
    h.logged(['systemctl','stop','vwg-m-linux-app'])
    if core.sha(archive)!=proof['sha256']:raise ValueError('PostgreSQL-terugval wijkt af')
    restore_component_pg(h,archive)
    if h.pg_fingerprint()!=proof['tables'] or h.database_metadata()!=proof['database']:
     raise RuntimeError('PostgreSQL-terugval wijkt af van de beginstaat')
   if switched:
    core.set_current(root,old)
    switch_presentation_consumers(h,new,old)
    record_production_commits(old)
   elif app_stopped:
    h.logged(['systemctl','start','vwg-m-linux-app'])
    h.health(old)
   core.atomic_json(journal_path,prior_journal)
   if getattr(h,'timers',[]):h.logged(['systemctl','start',*h.timers])
   if fence:h.logged(['nft','delete','table','inet',COMPONENT_FENCE])
  except BaseException:
   core.atomic_json(journal_path,journal|dict(phase='recovery_failed',postgresql_backup=str(backup),
                                             timers=getattr(h,'timers',[])))
   raise
  latch(False)
  raise
 if getattr(h,'timers',[]):h.logged(['systemctl','start',*h.timers])
 h.logged(['nft','delete','table','inet',COMPONENT_FENCE])


def production_presentation(stage,base,receipt,m,latch):
 check_production_release(stage,base,receipt,m)
 root=CONTROL/'production'
 marker=jsonfile(base/'presentation.json')
 component=marker['schema']==COMPONENT_SCHEMA
 if component and stage!='apply':
  raise ValueError('Na vrijgave vraagt PostgreSQL-herstel een afzonderlijke herstelbeslissing')
 baseline=core.safe_path(root/'releases',marker['base_release'])
 if marker['base_manifest_sha256']!=core.sha(baseline/'release.json'):
  raise ValueError('Basisrelease wijkt af van het presentatiepakket')
 package=core.safe_path(root/'releases',m['release_id'])
 before,after=(baseline,package) if stage=='apply' else (package,baseline)
 if core.current(root)!=before:raise ValueError('Actieve release past niet bij deze fase')
 h=LinuxHooks(jsonfile(root/'private/settings.json'))
 active_shiny=inspect_container(h.s['shiny'])
 if not active_shiny['State']['Running'] or not re.fullmatch(r'sha256:[0-9a-f]{64}',active_shiny.get('Image','')):
  raise ValueError('Geen actief vastgelegd Shiny-profiel')
 h.s.update(original_shiny=active_shiny,shiny_image=active_shiny['Image'])
 h.health(before)
 if stage=='apply':
  digest=jsonfile(base/'sealed.json')['sha256']
  if package.exists():
   stored=core.verify(package)
   if stored.get('gateway_package_sha256')!=digest or stored.get('source_commits')!=receipt['commits']:
    raise ValueError('Release-ID bestaat al met een andere identiteit')
  else:
   with tempfile.TemporaryDirectory(prefix='.presentation-',dir=package.parent) as scratch:
    candidate=Path(scratch)/'release'
    copy_payload(base/'payload',candidate)
    metadata=jsonfile(candidate/'release.json')
    metadata.update(source_commits=receipt['commits'],gateway_package_sha256=digest)
    core.atomic_json(candidate/'release.json',metadata)
    for folder,_,_ in os.walk(candidate):Path(folder).chmod(0o755)
    for name in ('release.json','www/release-config.json'):(candidate/name).chmod(0o644)
    candidate.rename(package)
 else:
  core.verify(baseline)
 if component:
  activate_website_component(root,before,after,h,latch,marker['migrations'])
 else:
  activate_presentation(root,before,after,h,latch,record_production_commits)


def production_action(stage,commit,base,receipt,m):
 check_production_release(stage,base,receipt,m)
 root=CONTROL/'production';config=root/'private/settings.json'
 s=jsonfile(config) if config.exists() else initialize_settings(commit,False);h=LinuxHooks(s)
 legacy_baseline(h)
 if stage=='apply':
  live=set(h.sql("SELECT table_name FROM information_schema.tables WHERE table_schema='Meijendel';").splitlines())
  unknown=live-sql_objects(base/'payload'/core.sql_source(m))-set(OBJECTS)
  if unknown:h.ndff_transition=check_ndff_transition(h,base,unknown)
  package=root/'releases'/m['release_id']
  digest=jsonfile(base/'sealed.json')['sha256']
  if package.is_symlink():raise ValueError('Release-ID is een symbolische koppeling')
  if package.exists():
   stored=core.verify(package)
   if stored.get('source_commits')!=receipt['commits'] or stored.get('gateway_package_sha256')!=digest:
    raise ValueError('Release-ID hoort bij een ander verzegeld pakket')
  else:
   copy_payload(base/'payload',package);meta=jsonfile(package/'release.json');meta['source_commits']=receipt['commits'];meta['gateway_package_sha256']=digest;core.atomic_json(package/'release.json',meta);make_readable(package)
  try:core.activate(root,package,h)
  finally:
   if (root/'journal.json').exists() and jsonfile(root/'journal.json').get('phase') in ('active','restored','rolled_back') and getattr(h,'timers',[]):h.logged(['systemctl','start',*h.timers])
  for name in ('Meijendel','VWG_M'):
   value=receipt['commits'][name]
   path=STATE/(name+'.commit');temp=path.with_name(path.name+'.next');temp.write_text(value+'\n');temp.replace(path)
  if getattr(h,'timers',[]):h.logged(['systemctl','start',*h.timers])
 elif stage=='rollback':
  try:core.rollback(root,h)
  finally:
   if (root/'journal.json').exists() and jsonfile(root/'journal.json').get('phase') in ('active','restored','rolled_back') and getattr(h,'timers',[]):h.logged(['systemctl','start',*h.timers])


def dashboard(root,port):
 root=Path(root).resolve()
 class Handler(http.server.SimpleHTTPRequestHandler):
  def do_GET(self):
   path=urllib.parse.urlsplit(self.path).path
   if path in ('/Meijendel.sql','/meijendel.sql'):
    active=core.current(root);source=active/core.sql_source(jsonfile(active/'release.json'));self.send_response(200);self.send_header('Content-Type','text/plain');self.send_header('Content-Length',str(source.stat().st_size));self.end_headers()
    with source.open('rb') as data:shutil.copyfileobj(data,self.wfile)
    return
   match=re.fullmatch(r'/releases/([A-Za-z0-9][A-Za-z0-9._-]{0,99})/www/(.*)',path)
   if not match:
    active=core.current(root);self.send_response(307);self.send_header('Location','/releases/'+active.name+'/www/'+self.path.lstrip('/'));self.end_headers();return
   self.directory=str(root/'releases'/match[1]/'www');self.path='/'+match[2];super().do_GET()
  def log_message(self,*args):pass
 http.server.ThreadingHTTPServer(('127.0.0.1',int(port)),Handler).serve_forever()


def website(package):
 package=Path(package).resolve();os.chdir(package/'website');sys.path.insert(0,str(package/'website'))
 manifest=jsonfile(package/'release.json')
 url=urllib.parse.urlsplit(os.environ['DATABASE_URL'])
 if manifest['mode']=='local_rehearsal' and not re.fullmatch('/vwg_integral_[0-9a-f]{12}',url.path):raise RuntimeError('Geen geïsoleerde CMS-verbinding')
 from app import main
 main.GROUP_DENSITY_CSV=package/'www/groepen_grafieken/groep_dichtheid.csv';main.GROUP_SPECIES_CSV=package/'www/groepen_grafieken/groep_soorten.csv'
 import uvicorn
 uvicorn.run(main.app,host='127.0.0.1',port=int(os.environ['VWG_INTEGRAL_WEBSITE_PORT']))


def main():
 if len(sys.argv)>1 and sys.argv[1] in ('_website','_dashboard'):
  if os.geteuid()==0:raise SystemExit('Diensten draaien nooit als root')
  if sys.argv[1]=='_website':return website(sys.argv[2])
  return dashboard(sys.argv[2],sys.argv[3])
 def interrupted(signum,frame):raise RuntimeError('Onderbroken Linux-release: '+str(signum))
 def upload_expired(signum,frame):raise RuntimeError('Ontvangsttermijn voor Meijendel-pakket is verlopen')
 for signum in (signal.SIGTERM,signal.SIGINT,signal.SIGHUP):signal.signal(signum,interrupted)
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('stage',choices=['preflight','rehearse','apply','apply-queued','receive-queued','apply-component-queued','receive-component-queued','finalize-plan-queued','finalize-queued','adopt-finalization-queued','rollback','cleanup','recover'])
 parser.add_argument('commit');parser.add_argument('sha256');parser.add_argument('byte_count',nargs='?');a=parser.parse_args()
 layout(a.commit,True)
 if os.geteuid()!=0:raise SystemExit('Alleen via de gesloten root-gateway')
 secure_file(Path(__file__));secure_file(INSTALL/'integral_release.py')
 if not re.fullmatch('[0-9a-f]{64}',a.sha256):raise ValueError('Exacte pakkethash vereist')
 requested=a.stage
 component_only=requested in ('apply-component-queued','receive-component-queued')
 a.stage,queued=queue_stage(requested)
 size=None
 if a.stage=='receive':
  if not re.fullmatch('[1-9][0-9]{0,10}',a.byte_count or ''):parser.error('Exacte pakketgrootte vereist')
  size=int(a.byte_count)
 elif a.byte_count is not None:parser.error('Pakketgrootte is alleen toegestaan bij ontvangst')
 with global_lock() as start_mutation:
  # Recheck after taking the lock to close the activation race.
  if queue_stage(requested)!=(a.stage,queued):
   raise ValueError('Wachtrijbeleid is gewijzigd; begin opnieuw')
  if a.stage=='receive':
   signal.signal(signal.SIGALRM,upload_expired);signal.alarm(RECEIVE_TIMEOUT)
   try:response=receive_release(a.commit,a.sha256,size,sys.stdin.buffer,component_only=component_only)
   finally:signal.alarm(0)
   print(json.dumps(response));return
  if queued and a.stage=='finalize-plan':
   queue_check('check',a.sha256)
  if queued and a.stage in ('finalize','adopt-finalization'):
   queue_check('authorize',a.sha256)
   queue_check('require-active',a.sha256)
  if a.stage in ('finalize-plan','finalize','adopt-finalization'):
   active=current_release_identity()
   if active['commits']['Meijendel']!=a.commit or active['package_digest']!=a.sha256:raise ValueError('Beheeractie hoort niet bij de actieve release')
   if a.stage=='adopt-finalization':
    context=collect_finalization_context();now=datetime.now(timezone.utc);activated=context['journal'].get('activated_at') or now.isoformat().replace('+00:00','Z')
    adopt_finalization_state(FINALIZATION_STATE,active,activated,now=now);print('INTEGRAL_ADOPT_FINALIZATION_OK');return
   if a.stage=='finalize-plan':
    print(json.dumps(plan_current_finalization(a.commit,a.sha256),sort_keys=True));return
   print(json.dumps(finalize_current(a.commit,a.sha256,start_mutation),sort_keys=True));return
  if queued:
   sealed=CONTROL/'packages'/a.sha256
   secure_file(sealed/'sealed.json');secure_file(sealed/'preflight.json')
   root_directory(sealed,0o700)
   if jsonfile(sealed/'sealed.json')!={'commit':a.commit,'sha256':a.sha256}:
    raise ValueError('Verzegelde pakketidentiteit wijkt af')
  if a.stage=='recover':
   root=CONTROL/'production';package=core.current(root);m=core.verify(package)
   if m.get('legacy') or m.get('source_commits',{}).get('Meijendel')!=a.commit or m.get('gateway_package_sha256')!=a.sha256:raise ValueError('Herstel past niet bij de opgeslagen actieve release')
   s=jsonfile(root/'private/settings.json');s['caddy_source']=Path('/etc/caddy/Caddyfile').read_text();s['website_env']=env_file('/etc/vwgm/vwg-m-linux-app.env')
   recovery=jsonfile(root/'recovery-runtime.json');s['shiny_image']=recovery['shiny_image']
   if not re.fullmatch('sha256:[0-9a-f]{64}',s['shiny_image']):raise ValueError('Geen exact herstelde Shiny-image')
   h=LinuxHooks(s)
   try:h.stop();h.start(package);h.health(package)
   except Exception:
    h.stop();raise
   if getattr(h,'timers',[]):h.logged(['systemctl','start',*h.timers])
   print('INTEGRAL_HOST_RECOVERY_OK');return
  managed_preflight=a.stage=='preflight' and (QUEUE_POLICY.exists() or QUEUE_POLICY.is_symlink())
  if managed_preflight:secure_file(QUEUE_POLICY)
  base,receipt,m=freeze(a.commit,a.sha256,allow_inbox=not (queued or managed_preflight))
  if component_only and not is_website_component(base):
   raise ValueError('Deze ingang aanvaardt uitsluitend een websitecomponent')
  if a.stage=='preflight':
   if base.name==NDFF_PACKAGE:
    h=LinuxHooks(jsonfile(CONTROL/'production/private/settings.json'))
    live=set(h.sql("SELECT table_name FROM information_schema.tables WHERE table_schema='Meijendel';").splitlines())
    unknown=live-sql_objects(base/'payload'/core.sql_source(m))-set(OBJECTS)
    if unknown:check_ndff_transition(h,base,unknown)
   if managed_preflight:
    check_production_release('apply',base,receipt,m);response=jsonfile(base/'preflight.json')
   else:
    response=production_preflight(receipt,m,root_owned=False);secret_json(base/'preflight.json',response)
   print(json.dumps(response));return
  if a.stage=='rehearse':
   if receipt.get('intent')!='isolated_trial' or m['mode']!='local_rehearsal' or m['year_to']>2025:raise ValueError('Alleen de uitdrukkelijke historische proef')
   evidence=CONTROL/'evidence'/(a.commit+'.json')
   if evidence.exists():
    result=jsonfile(evidence)
    if result.get('package_sha256')!=a.sha256 or not result.get('success') or production_identity()!=result.get('production_after'):raise ValueError('Ander of onvoltooid bewijs')
   else:result=exercise_trial(a.commit,base,m,a.sha256)
   print(json.dumps(result,sort_keys=True));return
  if a.stage=='cleanup':
   if receipt['intent']!='isolated_trial':raise ValueError('Cleanup is uitsluitend voor de proef')
   cleanup_trial(a.commit)
   shutil.rmtree(base)
   inbox=STATE/'integral-inbox'/(a.commit+'.tar.gz')
   if inbox.is_file() and not inbox.is_symlink() and core.sha(inbox)==a.sha256:inbox.unlink()
   print('INTEGRAL_TRIAL_CLEANUP_OK');return
  pending=CONTROL/'production/journal.json'
  if pending.exists() and jsonfile(pending).get('phase')=='recovery_failed':raise ValueError('Eerst het vastgelegde herstelincident oplossen')
  if queued:
   check_production_release(a.stage,base,receipt,m)
   queue_check('authorize',a.sha256)
   queue_check('require-active',a.sha256)
   if not (base/'presentation.json').is_file():start_mutation()
  if (base/'presentation.json').is_file():
   if not queued and jsonfile(base/'presentation.json')['schema']==COMPONENT_SCHEMA:
    raise ValueError('Websitecomponent vereist de beheerde wachtrij')
   production_presentation(a.stage,base,receipt,m,start_mutation)
  else:
   production_action(a.stage,a.commit,base,receipt,m)
  if a.stage=='apply':record_pending_finalization()
  print('INTEGRAL_'+a.stage.upper()+'_OK')
if __name__=='__main__':main()
