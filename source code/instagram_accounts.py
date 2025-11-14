import pandas as pd
import igraph as ig
nom_fichier_csv = 'instagram_accounts.csv'
donnees = pd.read_csv(nom_fichier_csv,sep=',')


id_user1=donnees['id_user']
nb_followers=donnees['nb_followers']
nb_following=donnees['nb_following']
nb_posts=donnees['nb_posts']
sex=donnees['sex']
id_followers=donnees['id_followers']
department=donnees['department']
email=donnees['email']
user_agent=donnees['user_agent']
birth_date=donnees['birth_date']
def to_age(ch):
    if 24-int(ch[6:])>0:
        return 24-int(ch[6:])
    return 124-int(ch[6:])
age=[to_age(i) for i in birth_date]
dict_indice={}
for i in range(len(id_user1)):
    dict_indice[id_user1[i]]=i
def id_to_indice(id):
    
    return dict_indice[id]
        
        
# A=[[0 for _ in range(100)] for _ in range (100)]
# for i in range(len(id_user[:100])):
#     for j in id_followers[i][1:-1].replace(' ','').split(',')[:100]:
#         c=id_to_indice(int(j))
#         if i<100 and c<100:
#             A[i][c]=1
# g=ig.Graph.Adjacency( A,mode='DIRECTED' )
# ig.plot(g,layout='circle')
# dict={i:[] for i in range(3047)}
# for i in range(3047):
#     for j in id_followers[i][1:-1].replace(' ','').split(','):
#         c=id_to_indice(int(j))
#         dict[i].append(c)

