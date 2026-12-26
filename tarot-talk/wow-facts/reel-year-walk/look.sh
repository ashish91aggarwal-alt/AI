# usage: look.sh clip out.jpg frames...
/tmp/v2/bin/python - "$@" <<'P'
import cv2,numpy as np,sys
c=cv2.VideoCapture(sys.argv[1]); L=[]
for i in map(int,sys.argv[3:]): c.set(1,i); L.append(cv2.resize(c.read()[1],(450,800),interpolation=3))
n=4; L+=[L[0]*0]*(-len(L)%n); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(L[k:k+n]) for k in range(0,len(L),n)]))
P
