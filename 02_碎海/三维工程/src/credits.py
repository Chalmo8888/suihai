"""Clip metadata. The title and seal are the only type on screen."""
AUDIO="“Oculus Audio Pack 01” by Oculus VR, LLC (https://developers.meta.com/vr/downloads/package/oculus-audio-pack-1/), licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Files renamed to the UCS naming convention, OGG previews transcoded from the original WAVs. 本片对部分录音作剪辑、变调、滤波和混音。"
def tags(title='碎海'):
    return ['-metadata','title='+title,'-metadata','comment='+AUDIO,'-metadata:s:v:0','language=zho','-metadata:s:a:0','language=zho']
