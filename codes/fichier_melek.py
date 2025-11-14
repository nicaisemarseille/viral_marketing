import pandas as pd
from instagram_accounts import age,id_to_indice,id_user1
import matplotlib.pyplot as plt
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import lognorm, norm


nom_fichier_csv = 'instagram_posts.csv'
donnees = pd.read_csv(nom_fichier_csv,sep=',')
id_user=donnees['id_user']
id_post=donnees['id_post']
date=donnees['date']
time=donnees['time']
half_day=donnees['half_day']
views=donnees['views']
reposts=donnees['reposts']
likes=donnees['likes']
comments=donnees['comments']
id_post_origin=donnees['id_post_origin']
link_clicks=donnees['link_clicks']
donation_tag=donnees['donation_tag']
donation_val=donnees['donation_val']
house_buy=donnees['house_buy']
def probability(agelimite):
    l,s=0,0
    for i in range(len(link_clicks)):
        if link_clicks[i]==True:
            l+=1
            c=id_to_indice(id_user[i])
            if age[c]<=agelimite:
                s+=1
    return s/l
# X=[i for i in range(1,64)]
# Y=[probability(i)-probability(i-1) for i in range(1,64)]
# plt.plot(X,Y)
# plt.xlabel('age')
# plt.ylabel("probailité d'avoir cet âge sachant qu'on a cliqué")
# plt.show()

def prob_reposts(agelimite):
    l,s=0,0
    for i in range(len(reposts)):
        c=id_to_indice(id_user[i])
        if age[c]<=agelimite:
            s+=reposts[i]
        l+=reposts[i]
    return s/l
def prob_views(agelimite):
    l,s=0,0
    for i in range(len(reposts)):
        c=id_to_indice(id_user[i])
        if age[c]<=agelimite:
            s+=views[i]
        l+=views[i]
    return s/l
# X=[i for i in range(1,64)]
# Y=[prob_views(i)-prob_views(i-1) for i in range(1,64)]
# plt.plot(X,Y)
# plt.xlabel('age')
# plt.ylabel("probabilité de voir le poste")
# plt.show()


def am_pm(ch,i):
    j=int(ch[:2])
    c=int(ch[3:5])
    if c>=30:
        j+=1
    if half_day[i]=='pm':
        j+=12
    return j

time_round=[am_pm(time[i],i) for i in range(len(time))]


Delta=[i for i in range(72)]
number_repost=[0 for _ in range(72)]

def idpost_to_indice(id):
    for i in range(len(id_post_origin)):
        if id_post[i]==id:
            return i
        
for i in range(len(id_user)):
    if id_post_origin[i]!=0:
        time_repost=time_round[i]
        j=idpost_to_indice(id_post_origin[i])
        time_post=time_round[j]
        delta=time_repost-time_post+24*(int(date[i][:2])-int(date[j][:2]))
        if delta!=0:
            number_repost[delta]+=1


import numpy as np
from scipy.stats import lognorm
from scipy.optimize import curve_fit
import matplotlib.pyplot as plt

print(Delta)
print("\n")
print(number_repost)