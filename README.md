# 碎海

**一只碗从桌沿落到地上。一艘纸船用这一瞬，走出了原先绕不出去的海。**

[![一弯青花瓷悬在逆光中，水和碎瓷向两侧飞散](02_碎海/成片/碎海%E3%80%80封面.jpg)](https://github.com/Chalmo8888/suihai/releases/download/v1.0.0/suihai-hd.mp4)

[**下载高清正片**](https://github.com/Chalmo8888/suihai/releases/download/v1.0.0/suihai-hd.mp4)　·　[还原 4K 原片](发行/下载与还原.md)　·　[四幕概念](02_碎海/创作/四幕概念.png)　·　[全部发行文件](https://github.com/Chalmo8888/suihai/releases/tag/v1.0.0)

影片长 **2 分 38 秒 12 帧**，共 3,804 帧。3840 × 1920，24 帧每秒，双声道。全片没有对白。建议戴上耳机，听一听风浪里两声相隔很近的瓷音。

| 青松 | 水幕 | 初阳 |
|:---:|:---:|:---:|
| ![白纸船经过青花松](发行/剧照/青松.jpg) | ![海碗碎裂，瓷片与水幕升起](发行/剧照/水幕.jpg) | ![纸船驶向日出](发行/剧照/初阳.jpg) |

## 放映

[高清正片](https://github.com/Chalmo8888/suihai/releases/download/v1.0.0/suihai-hd.mp4)是可直接播放的完整 MP4。4K 原片采用无损分卷，两个分卷合并后得到同一个 H.264 文件，无需重新编码。

[下载本版源码](https://github.com/Chalmo8888/suihai/archive/refs/tags/v1.0.0.zip)并解压，在含有 `restore.py` 的目录里运行下面一行。还原工具只用 Python 3.10 及以上版本的标准库。

```shell
python restore.py 4k
```

还原工具会自动下载、合并和校验，成片位于 `02_碎海/成片/碎海.mp4`。也可以[手动下载分卷、母版或单独的素材包](发行/下载与还原.md)。

## 从一片海到一只碗

[导演本](02_碎海/创作/导演本.md)　·　[逐镜时码](02_碎海/创作/镜头表.csv)　·　[制作说明](发行/制作说明.md)　·　[放映核验](发行/放映核验.md)

- **纸船**　[折纸网格](02_碎海/三维工程/src/vessel.py)与[海面](02_碎海/三维工程/src/brine.py)共用空间坐标。镜头沿着纸船的折痕后退，风浪逐渐显出碗口的弧度。[衔接脚本](02_碎海/三维工程/src/shore.py)记录了两种尺度的曝光如何交接。
- **水与瓷**　[书斋与瓷碗](02_碎海/三维工程/src/kiln.py)在 Blender 中搭建。113 块碎瓷各自运动，掉进水里的青花松枝化成墨，出水时又成为远山。
- **题字**　[笔锋路径](02_碎海/三维工程/src/brush.py)、[墨迹扩散](02_碎海/三维工程/src/carbon.py)和[金箔](02_碎海/三维工程/src/tidefoil.py)控制片头的「海」和片尾的「碎海」。末笔收住，落一枚「舟」印。

画面采用本地三维建模、物理模拟和逐帧渲染。静态概念与部分美术纹理由 ImageGen 制作，片名字形来自书法原稿。全片未使用视频生成模型。

## 继续剪辑或重做场景

| 需要的内容 | 在源码根目录运行 |
| --- | --- |
| 三个 Blender 场景、贴图及水体缓存 | `python restore.py scenes` |
| 33 个独立剪辑镜头、10 位母版、声音分轨与剪辑工程 | `python restore.py edit` |
| 全部定稿、三维工程和配套素材 | `python restore.py project` |

使用 Blender 5.2 打开 `02_碎海/三维工程` 中的场景或剪辑文件。[下载与还原](发行/下载与还原.md)列出空间需求、独立素材包、模拟数据、断点续传和离线校验方法。

## 素材与声音

部分音效取自 Oculus VR, LLC 的 [Oculus Audio Pack 01](https://developers.meta.com/vr/downloads/package/oculus-audio-pack-1/)，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 使用，经过剪辑、变调、滤波和混音。乐器单音来自 VSCO 2 Community Edition 和 Meta Piano，部分环境光与表面纹理来自 Poly Haven。转发时请保留[声音署名](02_碎海/成片/素材署名.txt)。[完整素材说明](02_碎海/创作/素材与声音署名.md)列出了作者、来源与许可。

另一部短片 [《归潮》](https://github.com/Chalmo8888/guichao) 里，一枚铜铃在干涸的港口等了一万年。
