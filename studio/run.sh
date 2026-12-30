# bash run.sh [fast] names...   sculpts several guests at once, four at a time
B="/c/Program Files/Blender Foundation/Blender 5.0/blender.exe"; F=""; [ "$1" = fast ] && F=fast && shift
export B F; printf '%s\n' "$@" | OMP_NUM_THREADS=2 xargs -P 4 -I{} sh -c 'timeout 140 "$B" -b --factory-startup -t 3 -P make.py -- $F {} > out/{}.log 2>&1; grep -hE "SCULPTED|DONE|Error|, line" out/{}.log | tail -4'
python sheet.py "$@"
