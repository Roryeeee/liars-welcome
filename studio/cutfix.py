import cv2, numpy as np
out=[]
for n in ('dolly','heron'):
    r=cv2.imread(f'out/ref/{n}.png',-1); c=r[...,:3].copy(); a=r[...,3]>128; lab=cv2.cvtColor(c,cv2.COLOR_BGR2LAB).astype(float); H,W=a.shape
    sm=cv2.GaussianBlur(lab,(0,0),4); seeds=[(int(W*.80),int(H*.12)),(int(W*.93),int(H*.35)),(int(W*.90),int(H*.68))] if n=='dolly' else [(int(W*.10),int(H*.25)),(int(W*.85),int(H*.35)),(int(W*.90),int(H*.55)),(int(W*.70),int(H*.80)),(int(W*.22),int(H*.52))]
    d=np.min([np.linalg.norm(sm-sm[y,x],axis=2) for x,y in seeds],0); m=np.where(a,cv2.GC_PR_FGD,cv2.GC_BGD).astype(np.uint8); m[a&(d<11)]=cv2.GC_BGD
    cv2.grabCut(c,m,None,np.zeros((1,65)),np.zeros((1,65)),5,cv2.GC_INIT_WITH_MASK); b=np.isin(m,(1,3)).astype(np.uint8); b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((15,15))); b=cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((5,5))); k,l,s,_=cv2.connectedComponentsWithStats(b); b=(l==1+s[1:,4].argmax()).astype(np.uint8)
    q=b.copy(); mm=np.zeros((H+2,W+2),np.uint8); q=cv2.copyMakeBorder(b,1,1,1,1,cv2.BORDER_CONSTANT); mm=np.zeros((H+4,W+4),np.uint8); cv2.floodFill(q,mm,(0,0),2); hole=(q[1:-1,1:-1]==0); k,l,s,_=cv2.connectedComponentsWithStats(hole.astype(np.uint8))
    for i in range(1,k): 
        if s[i,4]<6000: b[l==i]=1
    f=cv2.GaussianBlur(b.astype(np.float32),(0,0),1.5); cv2.imwrite(f'out/ref/{n}.png',np.dstack([c,(f*255).astype(np.uint8)])); t=(c*f[...,None]+255*(1-f[...,None])).astype(np.uint8); o=np.full((600,600,3),255,np.uint8); z=600/max(H,W); t=cv2.resize(t,None,fx=z,fy=z); o[:t.shape[0],:t.shape[1]]=t; out.append(o)
cv2.imwrite('out/_fix.png',np.hstack(out))
