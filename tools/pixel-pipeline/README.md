# خط Blender → بكسل آرت (تجربة أولى)
```bash
blender -b --python tools/pixel-pipeline/chest.py -- /abs/path/chest_3d.png   # مجسم + تصيير بزاوية علوية 3/4
python3 tools/pixel-pipeline/pixelize.py chest_3d.png chest_px.png 72         # تصغير + لوحة ألوان + حد خارجي
```
لوحة الألوان في `pixelize.py` مسودة ستُستبدل باللوحة المعتمدة في مرحلة الهوية.
