#!/usr/bin/env python3
"""Maak het L1-masker en afstandsraster uit een WENR-LGN-uitsnede op 5 m."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor
from xml.etree import ElementTree as ET

import numpy as np
import rasterio as rio
from scipy.ndimage import distance_transform_edt


INCLUDED = {11,12,16,*range(31,48),321,322,323,331,332,333}


def fetch_class(x, y, year):
    args = dict(map=f'/etc/mapserver/LGN{year}.map', SERVICE='WMS', VERSION='1.1.1',
                REQUEST='GetFeatureInfo', LAYERS=f'LGN{year}', QUERY_LAYERS=f'LGN{year}',
                STYLES='', SRS='EPSG:28992', BBOX=f'{x-12.5},{y-12.5},{x+12.5},{y+12.5}',
                WIDTH=5, HEIGHT=5, X=2, Y=2, FORMAT='image/png', INFO_FORMAT='text/html')
    with urlopen('https://mapserver.lgn.nl/?'+urlencode(args), timeout=15) as result:
        body = result.read()
        try:
            return int(json.loads(body)['class'].split(' - ')[0])
        except (ValueError, KeyError) as error:
            raise ValueError(f'Geen LGN-klasse voor {x},{y}: {body[:350]!r}') from error


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ('raster','sld','mask','distance','audit'):
        p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--year', choices=(2019,2020), type=int, default=2019)
    args = p.parse_args()
    colors = {}
    for item in ET.parse(args.sld).getroot().iter():
        if item.tag.endswith('ColorMapEntry'):
            colors.setdefault(int(item.attrib['color'][1:],16),set()).add(int(item.attrib['quantity']))
    with rio.open(args.raster) as src:
        if src.crs.to_epsg()!=28992 or src.res != (5,5):
            raise ValueError('LGN-bron ligt niet op het RD-rooster van 5 meter')
        profile = src.profile
        if src.count == 1:
            data = src.read(1)
            included = np.isin(data, list(INCLUDED))
            sea = data == 17
            checked = []
        else:
            channels = src.read().astype('uint32')
            rgb = channels[0]*65536 + channels[1]*256 + channels[2]
            included = np.zeros(rgb.shape, dtype=bool)
            sea = np.zeros_like(included)
            checked = []
            jobs = []
            for tint in np.unique(rgb):
                if tint not in colors:
                    raise ValueError(f'Onbekende LGN-kleur {tint:06x}')
                options = colors[tint]
                selected = rgb == tint
                rows, cols = np.nonzero(selected)
                if tint and len({(code in INCLUDED,code==17) for code in options})>1:
                    jobs.extend((int(row),int(col),options,False) for row,col in zip(rows,cols))
                else:
                    if tint:
                        jobs.append((int(rows[len(rows)//2]),int(cols[len(rows)//2]),options,True))
                    included[selected] = next(iter(options)) in INCLUDED
                    sea[selected] = next(iter(options)) == 17
            def identify(job):
                row, col, options, sample = job
                x,y = src.xy(row,col)
                code = fetch_class(x,y,args.year)
                if code not in options:
                    raise ValueError(f'WENR-klasse {code} past niet bij kleur {rgb[row,col]:06x}')
                return row,col,code,sample
            with ThreadPoolExecutor(max_workers=8) as pool:
                for row,col,code,sample in pool.map(identify,jobs):
                    checked.append((row,col,code,sample))
                    included[row,col] = code in INCLUDED
                    sea[row,col] = code==17
        if not sea.any():
            raise ValueError('LGN-uitsnede bevat geen zout water')
        profile.pop('photometric',None)
        profile.update(count=1,dtype='uint8',nodata=None,compress='deflate',interleave='band')
        with rio.open(args.mask,'w',**profile) as sink:
            sink.write(included.astype('uint8'),1)
        np.save(args.distance,(distance_transform_edt(~sea)*5).astype('float32'))
    args.audit.write_text(json.dumps({'jaar':args.year,'raster':str(args.raster),
        'legenda':str(args.sld),'maskerklassen':sorted(INCLUDED),'zoutwatercellen':int(sea.sum()),
        'maskercellen':int(included.sum()),'wms_celcontroles':checked},indent=2)+'\n')


if __name__ == '__main__':
    main()
