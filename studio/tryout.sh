# small looks at guests side by side: bash tryout.sh test|draft|final [both] -- name ...
m="$1"; shift; x=""; [ "$1" = both ] && { x=both; shift; }; shift
for n in "$@"; do "/c/Program Files/Blender Foundation/Blender 5.0/blender.exe" -b --factory-startup -t 4 -P ballguest.py -- $n $m $x > out/$n.ball.log 2>&1 & done; wait
for n in "$@"; do echo $n; grep -E "Error|line [0-9]+|DONE" out/$n.ball.log | tail -4; done
