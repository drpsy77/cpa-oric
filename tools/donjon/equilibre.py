#!/usr/bin/env python3
"""Équilibre du donjon (docs/donjon.md) : des parties entières jouées par un
modèle simple (monstres un par un ou deux par deux, butin trouvé au fil de
l'étage, potion bue au tiers de la vie), avec MONSTRES.TXT et les formules de
DJEU. Affiche, pour chaque étage, la part des parties qui s'y terminent.
  equilibre.py"""
import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import random
T=[list(map(int,l.split())) for l in open('files/donjon/monstres.txt')]
R=random.randrange
def partie(np,eq,am,vm,groupe,ar=True,ab=True):
    vie=vmax=20; force=3; niv=1; xp=0; pot=0; arme=arm=0
    for et in range(1,9):
        ks=[k for k in range(9) if T[k][0]<=et<=T[k][1]]
        ms=[random.choice(ks) for _ in range(3+et+R(3))]
        if et==8: ms.append(9)
        ramasse=[random.randrange(len(ms)) for _ in range(np())]
        ea=R(len(ms)) if eq and ar and R(2) else -1; eb=R(len(ms)) if eq and ab and R(2) else -1
        i=0
        while i<len(ms):
            g=ms[i:i+(2 if R(100)<groupe else 1)]
            viv=[[k,T[k][2]*vm//10] for k in g]; t=0
            while viv:
                t+=1
                if pot and vie<=vmax//3: pot-=1; vie=min(vmax,vie+10+R(11))
                else:
                    k=viv[0][0]; F=force+arme; d=F//2+R(F+1)-T[k][4]
                    if d>0: viv[0][1]-=d
                    if viv[0][1]<=0:
                        xp+=T[k][5]; viv.pop(0)
                        while xp>=6*niv*niv: niv+=1; vmax+=6; vie+=6; force+=1
                for k,_ in viv:
                    if T[k][6]==2 and t%2: continue
                    for _ in range(2 if T[k][6]==3 else 1): vie-=max(0,R(T[k][3]*am//10+2)-R(arm+1))
                if vie<=0: return et
            for j in range(i,i+len(g)):
                pot+=ramasse.count(j)
                if j==ea: arme=max(arme,1+et//2+R(2))
                if j==eb: arm=max(arm,1+et//2+R(2))
            i+=len(g); vie=min(vmax,vie+R(3)+1)
    return 9
def montre(nom,*a,n=1500,**k):
    c=[0]*10
    for _ in range(n): c[partie(*a,**k)]+=1
    print('%-34s'%nom,' '.join('%3d'%(100*c[e]//n) for e in range(1,9)),'| gagne %d%%'%(100*c[9]//n))
P0=lambda:0; P1=lambda:R(2); P2=lambda:1+R(2); PU=lambda:1
if __name__=='__main__':
    montre('rien',P0,0,10,10,25); montre('potions seules 1-2',P2,0,10,10,25)
    montre('armes seules',P0,1,10,10,25,ab=False); montre('armures seules',P0,1,10,10,25,ar=False); montre('tout, 1-2 potions',P2,1,10,10,25)
