// node tex.mjs <lista.json> : [{in,out,lado,tipo:'cor'|'nor'|'rug'|'hdr'}]
import fs from 'fs'; import sharp from 'sharp'; import { encodeToKTX2 } from 'ktx2-encoder';
const L = JSON.parse(fs.readFileSync(process.argv[2]));
const dec = async b => { const { data, info } = await sharp(Buffer.from(b)).ensureAlpha().raw().toBuffer({ resolveWithObject: true }); return { data: new Uint8Array(data), width: info.width, height: info.height } };
for (const t of L) {
  if (fs.existsSync(t.out)) continue; const t0 = Date.now(); let r;
  if (t.tipo === 'hdr') r = await encodeToKTX2(new Uint8Array(fs.readFileSync(t.in)), { isHDR: true, isUASTC: true, imageType: 'hdr', hdrQualityLevel: 1, generateMipmap: false, needSupercompression: true });
  else { const png = await sharp(t.in).removeAlpha().resize(t.lado, t.lado, { fit: 'fill', kernel: 'lanczos3' }).png({ compressionLevel: 1 }).toBuffer(); const cor = t.tipo === 'cor', u = t.uastc;
    r = await encodeToKTX2(new Uint8Array(png), { isUASTC: !!u, generateMipmap: true, imageDecoder: dec, isPerceptual: cor, isSetKTX2SRGBTransferFunc: cor, isNormalMap: t.tipo === 'nor' && !u, qualityLevel: t.q ?? 200, compressionLevel: 2, needSupercompression: !!u, enableRDO: !!u, rdoQualityLevel: cor ? 1 : .8, uastcLDRQualityLevel: 1 }); }
  fs.writeFileSync(t.out, r); console.log(t.out, (r.length / 1048576).toFixed(2), 'MB', Date.now() - t0, 'ms');
}
