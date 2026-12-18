#!/usr/bin/env python3
"""Controleer LGN2019-invoer, bronparen en kaveldekking van de L1-proef."""
import argparse
from contextlib import ExitStack
import csv
import json
from pathlib import Path

import numpy as np
import rasterio as rio
from rasterio.features import rasterize
from rasterio.windows import Window, from_bounds, transform
import tifffile
import torch

from lansu_l1_2020 import (
    ROOT, PARENT, PLOTS, digest, infer_parent, load_model, make_bands,
    project_path, starts,
)


def parent_location(index, height, width):
    if index < 100:
        row, col = divmod(index-1, width//PARENT)
        return row*PARENT,col*PARENT
    if index < 200:
        return height-PARENT,(index-101)*PARENT
    return min((index-201)*PARENT,height-PARENT),width-PARENT


def compare_zenodo(work, source, ahn):
    # Match the quarter orientation from RGB, then compare the remaining bands.
    images = ROOT/'werkbestanden/lansu-zelftraining-2026-11-23/runtime/data/data/images'
    dist = np.load(work/'lgn2019-afstand.npy')
    proof = {}
    with rio.open(work/'lgn2019-masker.tif') as mask:
        for tile, index in [('30EZ1',16),('30GN1',9)]:
            with ExitStack() as stack:
                rgb, cir, dsm, dtm = [stack.enter_context(rio.open(p)) for p in (
                    source/f'RGB_{tile}_2020.tiff',source/f'CIR_{tile}_2020.tiff',
                    ahn/f'R_{tile}.TIF',ahn/f'M_{tile}.TIF')]
                y,x = parent_location(index,rgb.height,rgb.width)
                bands,_,_ = make_bands(rgb,cir,dsm,dtm,mask,dist,y,x)
                for n in range(1,5):
                    name=f'{tile}_2020_{index}_{n}'
                    reference=tifffile.imread(images/f'{name}.tiff')
                    active=np.any(reference[:4]!=0,axis=0)
                    if not active.any():
                        proof[name]={'referentie_niet_nul':0}
                        continue
                    options=[(dy,dx,bands[:,dy:dy+2048,dx:dx+2048])
                             for dy in (0,2048) for dx in (0,2048)]
                    dy,dx,local=max(options,key=lambda o:np.count_nonzero(o[2][:3,::8,::8]==reference[:3,::8,::8]))
                    common=active & np.any(local[:4]!=0,axis=0)
                    entry={'kwart_offset':[dy,dx], 'gemeenschappelijk':int(common.sum()),
                           'masker_verschil':int((active != np.any(local[:4]!=0,axis=0)).sum())}
                    if common.any():
                        delta=local[:,common].astype('int32')-reference[:,common]
                        entry['exact_pct_per_band']=(100*np.mean(delta==0,axis=1)).round(5).tolist()
                        entry['mediaan_abs_per_band']=np.median(np.abs(delta),axis=1).tolist()
                        entry['p95_abs_per_band']=np.quantile(np.abs(delta),0.95,axis=1).tolist()
                    proof[name]=entry
    return proof


def compare_lgn(work):
    legacy = ROOT/'Resultaten/lansu-modelinvoer-2020-2026-11-13/outputs'
    with rio.open(work/'lgn2019-masker.tif') as new, rio.open(legacy/'LGN2020/LGN2020.tif') as old:
        plots=json.loads((work/'proefkavels.geojson').read_text())['features']
        study = (82385,461965,84370,463975)
        nw=from_bounds(*study,new.transform).round_offsets().round_lengths()
        ow=from_bounds(*study,old.transform).round_offsets().round_lengths()
        a = new.read(1, window=nw)==1
        b = np.isin(old.read(1,window=ow),[11,12,16,*range(31,44),45,46,47,321,322,323,331,332,333])
        distance19 = np.load(work/'lgn2019-afstand.npy')[int(nw.row_off):int(nw.row_off+nw.height),
                                                       int(nw.col_off):int(nw.col_off+nw.width)]
        from scipy.ndimage import distance_transform_edt
        ow_full=from_bounds(*new.bounds,old.transform).round_offsets().round_lengths()
        distance20 = distance_transform_edt(old.read(1,window=ow_full)!=17)*5
        distance20=distance20[int(nw.row_off):int(nw.row_off+nw.height),
                              int(nw.col_off):int(nw.col_off+nw.width)]
        net = (new.window_transform(nw),old.window_transform(ow))
        if net[0]!=net[1] or a.shape!=b.shape:
            raise ValueError('LGN2019 en LGN2020 liggen niet op hetzelfde rooster')
        return {f['properties']['naam']: {'5m_cellen':int(m.sum()),
                'oud_binnen':int((m&b).sum()),'nieuw_binnen':int((m&a).sum()),
                'maskerverschil':int((m&(a!=b)).sum()),
                'afstand_abs_m_max':float(np.abs(distance19[m]-distance20[m]).max()),
                'afstand_buiten_0_001m':int((np.abs(distance19[m]-distance20[m])>0.001).sum())}
                for f in plots for m in [rasterize([(f['geometry'],1)],out_shape=a.shape,
                    transform=net[0]).astype(bool)]}


def compare_model_windows(checkpoint, device):
    model=load_model(checkpoint,device)
    rng=np.random.default_rng(42)
    sample=rng.normal(size=(1,7,572,572)).astype('float32')
    with torch.inference_mode():
        full=model(torch.from_numpy(sample).to(device))[0].cpu().numpy()
        small=model(torch.from_numpy(sample[:,:,160:160+316,160:160+316]).to(device))[0].cpu().numpy()
    target=full[:,160:160+128,160:160+128]
    control=small[:,:128,:128]
    delta=np.abs(target-control)
    if not np.allclose(target,control,atol=0.0002,rtol=0.0001):
        raise ValueError('Modeluitvoer verschilt bij onderverdeling van vensters')
    return {'vergeleken_logits':int(delta.size),'max_abs':float(delta.max()),
            'afwijkende_klassen':int((target.argmax(0)!=control.argmax(0)).sum())}


def check_results(results, work):
    manifest=json.loads((results/'manifest.json').read_text())
    counts=np.zeros(7,dtype='int64')
    for spec in manifest['rasters']:
        p=results/spec['bestand']
        if digest(p)!=spec['sha256']:
            raise ValueError(f'Rasterhash wijkt af: {p}')
        with rio.open(p) as src:
            if src.crs.to_epsg()!=28992 or src.res!=(0.25,0.25) or src.nodata!=255:
                raise ValueError(f'Ongeldig rastercontract: {p}')
            for _, window in src.block_windows(1):
                arr=src.read(1,window=window,masked=True).compressed()
                if arr.size:
                    counts+=np.bincount(arr,minlength=7)
    p=results/'kaveloppervlakten.csv'
    if digest(p)!=manifest['kaveloppervlakten_sha256']:
        raise ValueError('CSV-hash wijkt af')
    with p.open() as handle:
        rows=list(csv.DictReader(handle))
    per_plot={k:[r for r in rows if r['kavel']==k] for k in PLOTS}
    if len(rows)!=40 or any(len(rs)!=8 or abs(sum(float(r['pct_kavel']) for r in rs)-100)>0.0001
                           for rs in per_plot.values()):
        raise ValueError('Onvolledige kaveloppervlaktes')
    sums=np.sum([[int(r['pixels']) for r in rs[:7]] for rs in per_plot.values()],axis=0)
    if not np.array_equal(sums,counts):
        raise ValueError('Rasterklassen en kaveloppervlakten wijken af')
    plots=json.loads((work/'proefkavels.geojson').read_text())['features']
    first=results/manifest['rasters'][0]['bestand']
    with rio.open(first) as src:
        grid=src.transform
    expected={}
    for f in plots:
        pts=[pt for ring in f['geometry']['coordinates'] for pt in ring]
        if f['geometry']['type'] == 'MultiPolygon':
            pts=[pt for poly in f['geometry']['coordinates'] for ring in poly for pt in ring]
        x,y=np.array(pts).T
        window=from_bounds(x.min()-.25,y.min()-.25,x.max()+.25,y.max()+.25,grid).round_offsets().round_lengths()
        ids=[(item['geometry'], i) for i,item in enumerate(plots,1)]
        label=next(i for i,item in enumerate(plots,1) if item==f)
        gridlabels=rasterize(ids,out_shape=(int(window.height),int(window.width)),
            transform=transform(window,grid),dtype='uint8')
        pixels=int((gridlabels==label).sum())
        key=f['properties']['naam'].replace('Meijendel k ','M')
        found=sum(int(r['pixels']) for r in per_plot[key])
        if pixels!=found:
            raise ValueError(f'Kavel {key}: verwacht {pixels} rastercellen, vond {found}')
        expected[key]=pixels
    return {'kaarten':len(manifest['rasters']),'pixels_per_klasse':counts.tolist(),
            'kavelpixels_tegen_geom':expected}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run',default='lansu-L1-2020-20261218')
    p.add_argument('--preprocessing-only',action='store_true')
    args=p.parse_args()
    work=project_path(ROOT/'werkbestanden'/args.run,'werkbestanden')
    results=project_path(ROOT/'Resultaten'/args.run,'Resultaten')
    source=ROOT/'bronnen/lansu-modelinvoer-2020-2026-11-13/downloads'
    ahn=ROOT.parent/'Habitat/Hoogte_AHN/2020'
    checkpoint=next((ROOT/'bronnen/Eva-Lansu-L1-2026-12-17/weights').iterdir())
    if args.preprocessing_only:
        proof={'lgn_5m':compare_lgn(work),'zenodo_25cm':compare_zenodo(work,source,ahn)}
        dest=results/'voorbewerking-controle.json'
    else:
        manifest=json.loads((results/'manifest.json').read_text())
        proof={'venstercontrole':compare_model_windows(checkpoint,manifest['device']),
               'resultaatcontrole':check_results(results,work)}
        dest=results/'uitvoer-controle.json'
    dest.write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
    print(dest)


if __name__=='__main__':
    main()
