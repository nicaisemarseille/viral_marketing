import pandas as pd
import igraph as ig

nom_fichier_csv = 'instagram_posts.csv'
donnees = pd.read_csv(nom_fichier_csv,sep=';')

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




