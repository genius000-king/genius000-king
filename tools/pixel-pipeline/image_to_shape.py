# صورة أمامية على خلفية بيضاء -> مجسم 3D (Hunyuan3D-2mini-Turbo، يعمل على المعالج نحو 5 دقائق).
# يحتاج: git clone https://github.com/Tencent-Hunyuan/Hunyuan3D-2 repo بجانبه، وtorch للمعالج، وtransformers==4.48.3 وdiffusers==0.32.2
# python3 image_to_shape.py front.png out_prefix [steps]
import sys, time
sys.path.insert(0, 'repo'); sys.path.insert(0, '/home/user/genius000-king/tools/pixel-pipeline')
import numpy as np, torch
from PIL import Image
from sheet_to_frames import cut_background
from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline
import trimesh
src, out = sys.argv[1], sys.argv[2]
steps = int(sys.argv[3]) if len(sys.argv) > 3 else 8
torch.set_num_threads(4)
im = np.array(Image.open(src).convert('RGBA'))
im = Image.fromarray(cut_background(im, tol=24))
im.save(out + '_input.png')
t = time.time()
pipe = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained('tencent/Hunyuan3D-2mini', subfolder='hunyuan3d-dit-v2-mini-turbo', variant='fp16', device='cpu', dtype=torch.float32)
pipe.enable_flashvdm(mc_algo='mc'); pipe.to(device='cpu', dtype=torch.float32)
print('loaded', round(time.time() - t), 's', flush=True)
t = time.time()
mesh = pipe(image=im, num_inference_steps=steps, octree_resolution=256, num_chunks=20000, generator=torch.manual_seed(1234), output_type='trimesh')[0]
mesh.export(out + '_raw.glb')
parts = mesh.split(only_watertight=False)
mesh = max(parts, key=lambda m: len(m.faces)) if len(parts) > 1 else mesh
print('shape', round(time.time() - t), 's faces', len(mesh.faces), flush=True)
mesh.export(out + '.glb')
