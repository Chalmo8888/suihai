$filmBase=$PSScriptRoot
$src=Join-Path $filmBase '三维工程\src'
$work=Join-Path $filmBase '工作区'
$assets=Join-Path $filmBase '三维工程\assets'
$blender='C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
$env:KILN=$blender
$env:TMP=Join-Path $work 'temp'
$env:TEMP=$env:TMP
$env:TMPDIR=$env:TMP
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONUTF8='1'
$env:PYTHONPATH=Join-Path $work 'packages'
$env:PIP_CACHE_DIR=Join-Path $work 'pip'
$env:CUDA_CACHE_PATH=Join-Path $work 'cache\cuda'
$env:OPTIX_CACHE_PATH=Join-Path $work 'cache\optix'
$env:BLENDER_USER_RESOURCES=Join-Path $work 'blender'
$env:BLENDER_USER_CONFIG=Join-Path $work 'blender\config'
$env:BLENDER_USER_SCRIPTS=Join-Path $work 'blender\scripts'
$env:BLENDER_USER_DATAFILES=Join-Path $work 'blender\data'
$env:BLENDER_USER_EXTENSIONS=Join-Path $work 'blender\extensions'
$env:APPDATA=Join-Path $work 'roaming'
$env:LOCALAPPDATA=Join-Path $work 'local'
$env:XDG_CACHE_HOME=Join-Path $work 'cache'
$env:NUMBA_CACHE_DIR=Join-Path $work 'cache\numba'
$env:__GL_SHADER_DISK_CACHE='0'
$env:__GL_SHADER_DISK_CACHE_PATH=Join-Path $work 'cache\gl'
$env:OMP_NUM_THREADS='4'
$env:OPENBLAS_NUM_THREADS='2'
$env:OPENCV_IO_ENABLE_OPENEXR="1"
$env:OPENCV_FFMPEG_CAPTURE_OPTIONS='threads;3'
foreach($p in @($env:TEMP,$env:PYTHONPATH,$env:BLENDER_USER_CONFIG,$env:APPDATA,$env:LOCALAPPDATA,$env:XDG_CACHE_HOME,$env:__GL_SHADER_DISK_CACHE_PATH,$env:OPTIX_CACHE_PATH,$env:CUDA_CACHE_PATH)){
[IO.Directory]::CreateDirectory($p) | Out-Null}
$ffmpeg=python -B -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())"
function Invoke-Shard([string]$scriptName){python -B -u (Join-Path $src $scriptName) @args}
function Invoke-Kiln([string]$scriptName){$env:PYTHONPATH=''; try {& $blender -b --factory-startup -t 8 --python-exit-code 9 -P (Join-Path $src $scriptName) -- @args} finally {$env:PYTHONPATH=Join-Path $work 'packages'}}
