# Blendroid source backup

A backup of all Blendroid work until the `blendroid` repository exists. The baseline is
Wanderson-Magalhaes/blender_for_android at commit 741f7f79bb3853b348abecc1dde0b0ab15ce0f94
(tag `v5.3.1-android`), imported verbatim as the root commit d204ea0.

- `blendroid-main.patch.gz`: the whole difference from the baseline to `main` (a binary git diff).
  Restores from the public upstream alone:

      git clone https://github.com/Wanderson-Magalhaes/blender_for_android blendroid
      cd blendroid && git checkout 741f7f79bb3853b348abecc1dde0b0ab15ce0f94
      gunzip -c ../blendroid-main.patch.gz | git apply --binary
      git add -A && git add -f .github   # .github is in .gitignore upstream

- `blendroid-main.bundle`: the commits themselves (history and messages), on top of d204ea0.
  It needs a repository that has d204ea0 (the original working copy): `git fetch blendroid-main.bundle main`.
