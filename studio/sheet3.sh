# finish and lay out: bash sheet3.sh draft2|final2 width
for n in gulper moon grotte; do for l in "" _lie; do python feature.py out/${n}_$1$l.png out/${n}_$1${l}_f.png $2 & done; done; wait
