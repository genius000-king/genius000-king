# Blendroid source backup

`blendroid-main.bundle` holds every Blendroid commit on `main` after the upstream baseline
(Blender for Android tag `v5.3.1-android`). It is a backup until the `blendroid` repository exists.

Restore:

    git clone --branch v5.3.1-android https://github.com/Wanderson-Magalhaes/blender_for_android blendroid
    cd blendroid && git tag baseline/v5.3.1-android
    git fetch ../blendroid-main.bundle main:main && git checkout main
