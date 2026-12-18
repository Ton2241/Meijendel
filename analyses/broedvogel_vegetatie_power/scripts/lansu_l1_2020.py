#!/usr/bin/env python3
"""Reproduceer de L1-inferentie voor de vijf proefkavels of het gehele analysegebied."""
import argparse
from contextlib import ExitStack
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import time

import numpy as np
import rasterio as rio
from rasterio.features import rasterize
from rasterio.windows import Window, from_bounds, transform
import torch

from lansu_training_pilot import build_unet, CLASS_ORDER, NORMALIZATION_MEAN, NORMALIZATION_STD

T7 = Path('/Volumes/T7 Data')
ROOT = T7 / 'Home_Ton/Meijendel data/Landbedekking'
CHECKPOINT = '1f20696e79b06a0151fc52284042e76bfa2e44e5e3ecad8482602c9b53d1bfb3'
CLASSES = ('kaal zand', 'struweel', 'zoet water', 'gras', 'loofbomen', 'naaldbomen', 'overig')
PLOTS = {'M13s', 'M13', 'M14', 'M15', 'M16'}
SIZE, MASK, PAD = 2048, 1860, 94
PARENT = 4096


def project_path(path, group):
    base = ROOT / group
    path = Path(path)
    if not os.path.ismount(T7) or ROOT.resolve(strict=True) != ROOT:
        raise ValueError('T7-projectmap ontbreekt')
    if base.resolve(strict=True) != base or base not in path.resolve().parents:
        raise ValueError(f'Gebruik een pad onder {base}')
    return path.resolve()


def digest(path):
    with path.open('rb') as src:
        out = hashlib.sha256()
        for block in iter(lambda: src.read(4 << 20), b''):
            out.update(block)
    return out.hexdigest()


def load_model(checkpoint, device):
    if digest(checkpoint) != CHECKPOINT:
        raise ValueError('Checkpoint komt niet overeen met Eva’s SHA-256')
    declared = set(torch.serialization.get_unsafe_globals_in_checkpoint(checkpoint))
    allowed = {
        'numpy.core.multiarray._reconstruct': np._core.multiarray._reconstruct,
        'numpy.ndarray': np.ndarray,
        'numpy.dtype': np.dtype,
        'numpy.core.multiarray.scalar': np._core.multiarray.scalar,
    }
    if declared - allowed.keys():
        raise ValueError(f'Onverwachte checkpointtypen: {declared - allowed.keys()}')
    dtypes = [type(np.dtype(t)) for t in ('float64','float32','int64','int32','uint8','bool')]
    with torch.serialization.safe_globals(dtypes + [(allowed[key],key) for key in declared]):
        payload = torch.load(checkpoint, map_location='cpu', weights_only=True)
    if int(payload['epoch']) != 704:
        raise ValueError('Onverwacht checkpoint-epoch')
    aliases = {'encoder.enc_blocks.': 'encoder.', 'decoder.upconvs.': 'upconvs.',
               'decoder.dec_blocks.': 'decoder.'}
    state = {}
    for key, value in payload['model_state_dict'].items():
        for old, new in aliases.items():
            if key.startswith(old):
                key = new + key[len(old):]
                break
        if key in state:
            raise ValueError(f'Dubbele modelparameter {key}')
        state[key] = value
    model = build_unet(torch, input_channels=7, output_classes=7)
    model.load_state_dict(state, strict=True)
    return model.eval().to(device)


def starts(length, step):
    return sorted(set(range(0, length-step, step)) | {length-step})


def infer_parent(model, bands, keep, device, block=640):
    # Eva's pad_image duplicates the edge pixel, as does numpy symmetric.
    padded = np.pad(bands, ((0, 0), (PAD, PAD), (PAD, PAD)), mode='symmetric')
    scores = np.zeros((7, PARENT, PARENT), dtype='float32')
    with torch.inference_mode():
        for y in starts(PARENT, MASK):
            for x in starts(PARENT, MASK):
                if not keep[y:y+MASK, x:x+MASK].any():
                    continue
                # The U-net pools four times. Offset subwindows by multiples of
                # 16 from the original 2048 window to preserve pooling phase.
                for dy in range(0, MASK, block):
                    for dx in range(0, MASK, block):
                        h, w = min(block, MASK-dy), min(block, MASK-dx)
                        yy, xx = y+dy, x+dx
                        if not keep[yy:yy+h, xx:xx+w].any():
                            continue
                        ih, iw = ((n+2*PAD+15)//16*16 for n in (h,w))
                        chunk = padded[:, yy:yy+ih, xx:xx+iw].astype('float32')
                        chunk -= NORMALIZATION_MEAN[:, None, None]
                        chunk /= NORMALIZATION_STD[:, None, None]
                        logits = model(torch.from_numpy(chunk[None]).to(device))[0].cpu().numpy()
                        if logits.shape[1] < h or logits.shape[2] < w or not np.isfinite(logits).all():
                            raise ValueError(f'Ongeldige logits: {logits.shape}, verwacht ten minste {h}x{w}')
                        scores[:, yy:yy+h, xx:xx+w] += logits[:, :h, :w]
    return np.where(keep, scores.argmax(axis=0), 255).astype('uint8')


def matlab_round(values):
    return np.floor(values + 0.5).clip(0, 65535).astype('uint16')


def resize_indices(start, length, src_size, dst_size):
    return np.floor((np.arange(start, start+length)+0.5)*src_size/dst_size).astype(int)


def height(src, y, x, dst_height, dst_width):
    rows = resize_indices(y, PARENT, src.height, dst_height)
    cols = resize_indices(x, PARENT, src.width, dst_width)
    view = src.read(1, window=Window(cols[0], rows[0], cols[-1]-cols[0]+1, rows[-1]-rows[0]+1))
    return view[np.ix_(rows-rows[0], cols-cols[0])]


def distance_for_parent(dist, lg, xmin, ymax):
    # MATLAB locates the nearest eastern / southern cell coordinate, resolves
    # ties by first index and resizes this inclusive subset as a 4096-square.
    x0 = (xmin+0.25-lg.left)/5-1
    x1 = (xmin+PARENT*0.25-lg.left)/5-1
    y0 = (lg.top-ymax+0.25)/5
    y1 = (lg.top-ymax+PARENT*0.25)/5
    c0, c1, r0, r1 = (int(math.ceil(v-0.50000001)) for v in (x0, x1, y0, y1))
    if min(c0, r0) < 0 or r1 >= dist.shape[0] or c1 >= dist.shape[1]:
        raise ValueError('Afstandsraster dekt de oudertegel niet')
    cols = resize_indices(0, PARENT, c1-c0+1, PARENT)
    rows = resize_indices(0, PARENT, r1-r0+1, PARENT)
    return matlab_round(dist[np.ix_(r0+rows, c0+cols)])


def make_bands(rgb, cir, dsm, dtm, mask, dist, y, x):
    window = Window(x, y, PARENT, PARENT)
    tr = transform(window, rgb.transform)
    out = np.empty((7, PARENT, PARENT), dtype='uint16')
    out[:3] = rgb.read((1, 2, 3), window=window)
    out[3] = cir.read(1, window=window)
    surface = height(dsm, y, x, rgb.height, rgb.width)
    terrain = height(dtm, y, x, rgb.height, rgb.width)
    # DSM and CH follow the two separately rounded/saturated MATLAB bands.
    out[4] = matlab_round(np.where(surface > 3427000000, 0, surface)*100)
    with np.errstate(over='ignore', invalid='raise'):
        # A clipped +infinity matches MATLAB's saturating uint16 conversion.
        out[5] = matlab_round((surface-terrain)*100)
    out[6] = distance_for_parent(dist, mask.bounds, tr.c, tr.f)
    rows = np.floor((mask.bounds.top - (tr.f-(0.5+np.arange(PARENT))*0.25))/5).astype(int)
    cols = np.floor(((tr.c+(0.5+np.arange(PARENT))*0.25)-mask.bounds.left)/5).astype(int)
    if min(rows[0], cols[0]) < 0 or rows[-1] >= mask.height or cols[-1] >= mask.width:
        raise ValueError('LGN-masker dekt de oudertegel niet')
    inside = mask.read(1, window=Window(cols[0],rows[0],cols[-1]-cols[0]+1,rows[-1]-rows[0]+1))
    included = inside[np.ix_(rows-rows[0],cols-cols[0])] == 1
    out[:, ~included] = 0
    return out, included


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ('checkpoint', 'mask', 'distance', 'plots', 'rgb_cir', 'ahn', 'output'):
        p.add_argument('--'+arg.replace('_', '-'), type=Path, required=True)
    p.add_argument('--gebied', action='store_true',
                   help='Gebruik de actuele Natura 2000-kavelselectie en de oorspronkelijke GeoTiles-archiefbestanden')
    p.add_argument('--device', choices=('mps', 'cpu'), default='mps')
    p.add_argument('--block', type=int, default=640)
    args = p.parse_args()
    if args.block < 16 or args.block > 640 or args.block % 16:
        p.error('--block moet een veelvoud van 16 zijn tussen 16 en 640')
    project_path(args.checkpoint, 'bronnen')
    for key in ('mask', 'distance'):
        project_path(getattr(args, key), 'werkbestanden')
    if args.gebied:
        archive = ROOT.parent / 'Habitat/Luchtfoto’s/2020'
        if args.rgb_cir.resolve(strict=True) != archive:
            p.error('--gebied gebruikt het geregistreerde GeoTiles-archief voor 2020')
    else:
        project_path(args.rgb_cir, 'bronnen')
    dest = project_path(args.output, 'Resultaten')
    dest.mkdir(mode=0o700, exist_ok=True)
    csv_path = dest / 'kaveloppervlakten.csv'
    if csv_path.exists():
        raise FileExistsError(csv_path)
    plots = json.loads(args.plots.read_text())['features']
    geometries = {f["properties"].get("kavel", f["properties"]["naam"].replace("Meijendel k ", "M")):
                  f["geometry"] for f in plots}
    if args.gebied:
        if len(plots) != len(geometries) or {'M66','M91'} & geometries.keys() or not PLOTS <= geometries.keys():
            raise ValueError('Ongeldige Natura 2000-kavelselectie')
    elif set(geometries) != PLOTS:
        raise ValueError('Exact de vijf afgesproken kavels zijn vereist')
    model = load_model(args.checkpoint, args.device)
    dist = np.load(args.distance)
    if args.device == 'cpu':
        torch.set_num_threads(4)
    totals = {k:np.zeros(9, dtype='int64') for k in sorted(geometries)}
    card_codes = ('30DN2', '30EZ1', '30EZ2', '30GN1', '30GN2') if args.gebied else ('30EZ1', '30GN1')
    prefix = 'geotiles_' if args.gebied else ''
    products = []
    with rio.open(args.mask) as mask:
        for code in card_codes:
            with ExitStack() as stack:
                rgb, cir, dsm, dtm = [stack.enter_context(rio.open(path)) for path in (
                    args.rgb_cir / f'{prefix}RGB_{code}_2020.tiff', args.rgb_cir / f'{prefix}CIR_{code}_2020.tiff',
                    args.ahn / f'R_{code}.TIF', args.ahn / f'M_{code}.TIF')]
                if rgb.crs.to_epsg() != 28992 or rgb.transform != cir.transform or (rgb.height,rgb.width)!=(25002,20002):
                    raise ValueError('Onverwacht bronrooster luchtfoto')
                for y in starts(rgb.height, PARENT):
                    for x in starts(rgb.width, PARENT):
                        # The last parent tile overlaps its predecessor. Keep
                        # the original row-major tile at overlap pixels.
                        tr = transform(Window(x,y,PARENT,PARENT),rgb.transform)
                        footprint = rasterize([(g, i) for i,g in enumerate(geometries.values(),1)],
                            out_shape=(PARENT,PARENT),transform=tr,dtype='uint8')
                        py = max(0, y % PARENT and ((y//PARENT+1)*PARENT-y))
                        px = max(0, x % PARENT and ((x//PARENT+1)*PARENT-x))
                        if py: footprint[:py] = 0
                        if px: footprint[:, :px] = 0
                        # Two GeoTiles have a one-pixel apron on each side.
                        if args.gebied:
                            # Adjacent GeoTiles overlap by two quarter-metre cells.
                            # Only the nominal AHN card footprint owns output cells.
                            left = max(0, round((dsm.bounds.left-tr.c)/0.25))
                            right = min(PARENT, round((dsm.bounds.right-tr.c)/0.25))
                            top = max(0, round((tr.f-dsm.bounds.top)/0.25))
                            bottom = min(PARENT, round((tr.f-dsm.bounds.bottom)/0.25))
                            footprint[:top] = 0
                            footprint[bottom:] = 0
                            footprint[:, :left] = 0
                            footprint[:, right:] = 0
                        elif code == '30EZ1' and y+PARENT == rgb.height:
                            footprint[-2:] = 0
                        if not footprint.any():
                            continue
                        begin = time.monotonic()
                        bands, included = make_bands(rgb,cir,dsm,dtm,mask,dist,y,x)
                        values = infer_parent(model,bands,(footprint>0)&included,args.device,args.block)
                        out = dest / f'L1_2020_{code}_{y}_{x}.tif'
                        with rio.open(out,'w',driver='GTiff',width=PARENT,height=PARENT,count=1,
                                      crs=rgb.crs,transform=tr,dtype='uint8',nodata=255,
                                      compress='DEFLATE',tiled=True) as target:
                            target.write(values,1)
                        for idx,k in enumerate(geometries,1):
                            vals = values[footprint==idx]
                            totals[k][:7] += np.bincount(vals[vals<7],minlength=7)
                            totals[k][7] += np.count_nonzero(vals==255)
                            totals[k][8] += len(vals)
                        products.append({'bestand':out.name,'sha256':digest(out)})
                        print(out.name, round(time.monotonic()-begin,1), flush=True)
    with csv_path.open('x') as out:
        writer = csv.writer(out)
        writer.writerow(['kavel','klasse','pixels','ha','pct_kavel'])
        for k, counts in totals.items():
            if not counts[:7].sum() or counts[:8].sum()!=counts[8]:
                raise ValueError(f'Onvolledige kavel {k}: {counts}')
            for name,count in zip((*CLASSES,'buiten LGN-masker'),counts):
                writer.writerow([k,name,count,round(count*0.25**2/10000,6),round(100*count/counts[8],5)])
    (dest/'manifest.json').write_text(json.dumps({'jaar':2020,'checkpoint_sha256':CHECKPOINT,
        'torch':torch.__version__,'device':args.device,'block':args.block,
        'masker_sha256':digest(args.mask),'afstand_sha256':digest(args.distance),
        'gebied':args.gebied,'kavels':sorted(geometries),'kaartbladen':list(card_codes),
        'kavelgeometrie_sha256':digest(args.plots),
        'rasters':products,'kaveloppervlakten_sha256':digest(csv_path),
        'status':'modeluitvoer; onafhankelijke ecologische toets volgt'},indent=2)+'\n')


if __name__ == '__main__':
    main()
