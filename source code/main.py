import pandas as pd
import networkx as nx
import re
import matplotlib.pyplot as plt
import random
import numpy as np
from scipy.stats import lognorm 

nom_fichier_csv = 'instagram_accounts.csv'
donnees = pd.read_csv(nom_fichier_csv,sep=',')


id_user_fichier=donnees['id_user']
nb_followers=donnees['nb_followers']
nb_following=donnees['nb_following']
nb_posts=donnees['nb_posts']
sex=donnees['sex']
id_followers=donnees['id_followers']
department=donnees['department']
email=donnees['email']
user_agent=donnees['user_agent']
birth_date=donnees['birth_date']

# On lit le csv et on le convertit pour pouvoir l'exploiter en Python

id_user = list(set(id_user_fichier))   
# certains utilisateurs distincts avaient le même id. On decide de ne garder qu'un seul des 2 utilisateurs qui porte cet id.


id_follow2 = []
for s in id_followers:
    numbers = [int(num) for num in re.findall(r'\d+', s)]
    id_follow2.append(numbers)
#id_follow2 est une liste de listes où la liste en indice i est la liste des identifiants des voisins de i


id_to_index = {id: indice for indice, id in enumerate(id_user)}

liste_adj = [[id_to_index[id] for id in sublist] for sublist in id_follow2]
#liste_adj est une liste de listes où la liste en indice i est la liste des indices des voisins de i

G = nx.DiGraph()
for noeud, voisins in enumerate(liste_adj):
    G.add_node(noeud)
    G.add_edges_from((noeud, voisin) for voisin in voisins)
#G est le graphe des utilisateurs


def cout(graphe,i):
    return graphe.out_degree(i)*0.2
# renvoie le coût nécessaire pour que ce noeud fasse partie des premiers à partager le post de Greenpeace


budget_campagne_1 = 0.2*(131 + 140 + 77 + 124)
budget_campagne_2 = 2*budget_campagne_1

def verifie(graphe,hash,somme,budget):
    N = len(hash.keys())
    for i in range(N):
        if hash[i]>=0 and somme+hash[i]<=budget:
            return True
    return False
# cette fonction auxiliaire vérifie qu'il est encore possible d'ajouter des noeuds en respectant le budget imposé, et la 
# part de budget déjà utilisée


def strategie_random_seed(graphe,budget):
    N = nx.number_of_nodes(graphe)
    somme = 0
    hash = { i : cout(graphe,i) for i in range(N)}
    res = []
    while verifie(graphe,hash,somme,budget):
        x = random.randint(0,N-1)
        if hash[x]>=0 and somme+cout(graphe,x)<=budget:
            res.append(x)
            somme+=cout(graphe,x)
            hash[x]=-1
    return res
# renvoie une liste de noeuds initiaux qui respecte le budget imposé, en choisissant les noeuds au hasard 
# tant que c'est encore possible

def strategie_gloutonne_degre(graphe,budget):
    N = nx.number_of_nodes(graphe)
    somme = 0
    hash = { i : cout(graphe,i) for i in range(N)}
    res = []
    while verifie(graphe,hash,somme,budget):
        valid = {key: value for key, value in hash.items() if value >= 0 and value+somme<=budget}
        if valid =={}:
            break
        x = max(valid, key=valid.get)
        res.append(x)
        somme+=cout(graphe,x)
        hash[x]=-1
    return res
# Cette stratégie consiste à choisir les noeuds qui ont le plus d'abonnés pour noeuds initiaux. Puisqu'ils coûtent plus cher,
# on a tendance à obtenir peu de noeuds initiaux


def strategie_degre_dyn(graphe,budget_fl):
    n = nx.number_of_nodes(graphe)
    budget = 5*budget_fl
    dictionary = {i: graphe.out_degree(i) for i in range(n)}
    dp = [[0] * (int(budget) + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(int(budget) + 1):
            if dictionary[i - 1] <= j:
                dp[i][j] = max(dp[i - 1][j], dp[i - 1][j - dictionary[i - 1]] + dictionary[i - 1])
            else:
                dp[i][j] = dp[i - 1][j]
    subset = []
    i, j = n, int(budget)
    while i > 0 and j > 0:
        if dp[i][j] != dp[i - 1][j]:
            subset.append(i - 1)
            j -= dictionary[i - 1]
        i -= 1
    return subset
# Cette stratégie consiste à choisir le sous ensemble de noeuds initiaux qui maximise le nombre total d'abonnés en respectant 
# le prix imposé.

def strategie_closeness_glouton(graphe,budget):
    N = nx.number_of_nodes(graphe)
    somme = 0
    hash = { i : cout(graphe,i) for i in range(N)}
    close_central = nx.closeness_centrality(graphe)
    res = []
    while True:
        valid = {key: value for key, value in close_central.items() if value >= 0 and hash[key]+somme<=budget}
        if valid =={}:
            break
        x = max(valid, key=valid.get)
        res.append(x)
        somme+=cout(graphe,x)
        close_central[x]=-1
    return res
# Cette stratégie consiste à choisir les noeuds de plus grande closeness centrality tant que c'est possible.

def strategie_closeness_dyn(graphe,budget_fl):
    n = nx.number_of_nodes(G)
    budget = 5*budget_fl
    val = nx.closeness_centrality(graphe)
    dictionary = {i: graphe.out_degree(i) for i in range(n)}
    dp = [[0] * (int(budget) + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for w in range(int(budget) + 1):
            if dictionary[i - 1] > w:
                dp[i][w] = dp[i - 1][w]
            else:
                dp[i][w] = max(dp[i - 1][w], dp[i - 1][w - dictionary[i - 1]] + val[i - 1])
    subset = []
    i, j = n, int(budget)
    while i > 0 and j > 0:
        if dp[i][j] != dp[i - 1][j]:
            subset.append(i - 1)
            j -= dictionary[i - 1]
        i -= 1
    return subset
# cette stratégie consiste à choisir le sous ensemble de sommets qui maximise la centralité totale en 
# respectant le budget imposé

def strategie_eigenvector_glouton(graphe,budget):
    N = nx.number_of_nodes(graphe)
    somme = 0
    hash = { i : cout(graphe,i) for i in range(N)}
    eig = nx.eigenvector_centrality(graphe)
    res = []
    while True:
        valid = {key: value for key, value in eig.items() if value >= 0 and hash[key]+somme<=budget}
        if valid =={}:
            break
        x = max(valid, key=valid.get)
        res.append(x)
        somme+=cout(graphe,x)
        eig[x]=-1
    return res
# Cette stratégie consiste à choisir les noeuds de plus grande eigenvector centrality tant que c'est possible.

def strategie_eigenvector_dyn(graphe,budget_fl):
    n = nx.number_of_nodes(G)
    budget = 5*budget_fl
    val = nx.eigenvector_centrality(graphe)
    dictionary = {i: graphe.out_degree(i) for i in range(n)}
    dp = [[0] * (int(budget) + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for w in range(int(budget) + 1):
            if dictionary[i - 1] > w:
                dp[i][w] = dp[i - 1][w]
            else:
                dp[i][w] = max(dp[i - 1][w], dp[i - 1][w - dictionary[i - 1]] + val[i - 1])
    subset = []
    i, j = n, int(budget)
    while i > 0 and j > 0:
        if dp[i][j] != dp[i - 1][j]:
            subset.append(i - 1)
            j -= dictionary[i - 1]
        i -= 1
    return subset
# cette stratégie consiste à choisir le sous ensemble de sommets qui maximise la eigenvector centralité totale en 
# respectant le budget imposé

def strategie_betweenness_glouton(graphe,budget):
    N = nx.number_of_nodes(graphe)
    somme = 0
    hash = { i : cout(graphe,i) for i in range(N)}
    eig = nx.betweenness_centrality(graphe)
    res = []
    while True:
        valid = {key: value for key, value in eig.items() if value >= 0 and hash[key]+somme<=budget}
        if valid =={}:
            break
        x = max(valid, key=valid.get)
        res.append(x)
        somme+=cout(graphe,x)
        eig[x]=-1
    return res
# même raisonnement que pour les stratégies précédentes, mais ici on se concentre sur la betweenness centrality

def strategie_clustering_glouton(graphe,budget):
    N = nx.number_of_nodes(graphe)
    somme = 0
    hash = { i : cout(graphe,i) for i in range(N)}
    eig = nx.clustering(graphe)
    res = []
    while True:
        valid = {key: value for key, value in eig.items() if value >= 0 and hash[key]+somme<=budget}
        if valid =={}:
            break
        x = max(valid, key=valid.get)
        res.append(x)
        somme+=cout(graphe,x)
        eig[x]=-1
    return res
# Ici on utilise une stratégie gloutonne qui consiste à choisir les noeuds qui ont le plus grand coefficient de clustering local

def strategie_betweenness_dyn(graphe,budget_fl):
    n = nx.number_of_nodes(G)
    budget = 5*budget_fl
    val = nx.betweenness_centrality(graphe)
    dictionary = {i: graphe.out_degree(i) for i in range(n)}
    dp = [[0] * (int(budget) + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for w in range(int(budget) + 1):
            if dictionary[i - 1] > w:
                dp[i][w] = dp[i - 1][w]
            else:
                dp[i][w] = max(dp[i - 1][w], dp[i - 1][w - dictionary[i - 1]] + val[i - 1])
    subset = []
    i, j = n, int(budget)
    while i > 0 and j > 0:
        if dp[i][j] != dp[i - 1][j]:
            subset.append(i - 1)
            j -= dictionary[i - 1]
        i -= 1
    return subset
# on raisonne de la même façon qu'avec les autres centralités, mais ici on se base sur la betweenness centrality

def strategie_clustering_dyn(graphe,budget_fl):
    n = nx.number_of_nodes(G)
    budget = 5*budget_fl
    val = nx.clustering(graphe)
    dictionary = {i: graphe.out_degree(i) for i in range(n)}
    dp = [[0] * (int(budget) + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for w in range(int(budget) + 1):
            if dictionary[i - 1] > w:
                dp[i][w] = dp[i - 1][w]
            else:
                dp[i][w] = max(dp[i - 1][w], dp[i - 1][w - dictionary[i - 1]] + val[i - 1])
    subset = []
    i, j = n, int(budget)
    while i > 0 and j > 0:
        if dp[i][j] != dp[i - 1][j]:
            subset.append(i - 1)
            j -= dictionary[i - 1]
        i -= 1
    return subset


# on raisonne de la même façon qu'avec les autres centralités, mais ici on se base sur la betweenness centrality



# def strategie_katz_glouton(graphe,budget):
#     N = nx.number_of_nodes(graphe)
#     somme = 0
#     hash = { i : cout(graphe,i) for i in range(N)}
#     alpha = 0.1
#     beta = 1
#     k = nx.katz_centrality(graphe,alpha=alpha,beta=beta,max_iter=50)
#     res = []
#     while True:
#         valid = {key: value for key, value in k.items() if value >= 0 and hash[key]+somme<=budget}
#         if valid =={}:
#             break
#         x = max(valid, key=valid.get)
#         res.append(x)
#         somme+=cout(graphe,x)
#         k[x]=-1
#     return res

# # strategie de selection gloutonne sur la centralité de katz

# def strategie_katz_dyn(graphe,budget_fl):
#     n = nx.number_of_nodes(G)
#     budget = 5*budget_fl
#     alpha = 0.1
#     beta = 1
#     val = nx.katz_centrality(graphe,alpha =alpha,beta=beta)
#     dictionary = {i: graphe.out_degree(i) for i in range(n)}
#     dp = [[0] * (int(budget) + 1) for _ in range(n + 1)]
#     for i in range(1, n + 1):
#         for w in range(int(budget) + 1):
#             if dictionary[i - 1] > w:
#                 dp[i][w] = dp[i - 1][w]
#             else:
#                 dp[i][w] = max(dp[i - 1][w], dp[i - 1][w - dictionary[i - 1]] + val[i - 1])
#     subset = []
#     i, j = n, int(budget)
#     while i > 0 and j > 0:
#         if dp[i][j] != dp[i - 1][j]:
#             subset.append(i - 1)
#             j -= dictionary[i - 1]
#         i -= 1
#     return subset
# strategie qui renvoie le sous ensemble qui maximise la centralité de katz totale, en respectant le budget


# Le graphe est trop grand pour pouvoir calculer la centralite de katz

def followed(graphe,x):
    return list(graphe.predecessors(x))
# renvoie la liste des gens que x follow

memo = {}

def fact(n):
    if n in memo:
        return memo[n]
    elif n == 0 or n == 1:
        return 1
    else:
        memo[n]=n*fact(n-1)
        return memo[n]

def poisson(k,lam):
    return (pow(lam,k)*(1/fact(k))*np.exp(-lam))
# Renvoie la probabilité qu'une variable de loi de Poisson de paramètre lam prenne la valeur k


def lognorm_densite(x, mu, sigma):
    return lognorm.pdf(x, sigma, 0, np.exp(mu))
# renvoie la valeur de la densité d'une loi lognormale de paramètres mu,sigma en x



def boucle(graphe,liste_init,number_of_steps):
    N = nx.number_of_nodes(graphe)
    n_init = len(liste_init)
    heures_repost = [random.randint(0,23) for _ in range(n_init)]
    etats = {i:[0,0] for i in range(N)}
    mu = 2.84
    sigma = 0.63
    # Ces valeurs seront utilisées pour modéliser la probabilité de voir la vidéo sachant qu'un parent l'a repostée il y a un certain temps
    # (on utilisera une loi log-normale). Elles ont été obtenues par interpolation de la courbe de la proportion de reposts en fonction
    # de la durée qu'il s'est écoulé depuis le post qui a engendré le repost.
    for i,y in enumerate(liste_init):
        etats[y] = [4,heures_repost[i]]
    for i in range(number_of_steps):
        valid = {key : value for key,value in etats.items() if value[0]==0}
        for x in valid:
            vx = followed(graphe,x)
            vx_r = [key for key in vx if (etats[key][0]==4 or etats[key][0]==5) and etats[key][1]<i]
            for y in vx_r:
                k = 0
                while (i-k) > etats[y][1]:
                    k+=1
                
                test = random.random()
                if test<=lognorm_densite(k,mu,sigma):
                    test2=random.random()
                    test3=random.random()
                    test4=random.random()
                    test5=random.random()
                    if test5<=0.005:
                        don = np.random.normal(24.35,14)
                        # Ici on a utilisé une loi normale pour simuler les dons faits par les gens. La moyenne et l'écart
                        # type ont été mesurés sur les statistiques fournies
                        etats[x]=[5,i+1,don]
                    elif test4<=0.012:
                        etats[x]=[4,i+1]
                    elif test3<=0.1:
                        etats[x]=[3,i+1]
                    elif test2<=0.25:
                        etats[x]=[2,i+1]
                    else:
                        etats[x]=[1,i+1]
    return etats

# Cette fonction est celle qui permet d'effectuer les simulations sur notre modèle. On lui passse en argument le graphe
# sur lequel effectuer la simulation et la liste des sommets qui vont initialement partager le post, et le résultat
# renvoyé est un dictionnaire dont les clés sont les indices des noeuds du graphe. La valeur associée est une liste où le premier
# élément est l'état dans lequel le sommet se trouve, la 2eme coordonnée est l'itération à laquelle le sommet est passé dans 
# cet état, et la 3eme coordonnée n'existe que pour les sommets dans l'état 5 (ceux qui ont effectué un don): la valeur contenue
# est alors le montant du don effectué.


def kpis(etats,liste_init):
    n_init = len(liste_init)
    seen=0
    likes = 0
    clicks = 0
    reposts = 0
    donations = 0
    for x in etats:
        if etats[x][0]==1:
            seen+=1
        elif etats[x][0]==2:
            seen+=1
            likes+=1
        elif etats[x][0]==3:
            seen+=1
            likes+=1
            clicks+=1
        elif etats[x][0]==4:
            seen+=1
            likes+=1
            clicks+=1
            reposts+=1
        elif etats[x][0]==5:
            seen+=1
            likes+=1
            clicks+=1
            reposts+=1
            donations+=etats[x][2]
    return seen/n_init,((1/6)*likes+(2/6)*clicks+(3/6)*reposts)/seen,donations

# Cette fonction renvoie un triplet dont la 1ere coordonnée est le social lift, la seconde un indicateur
# d'engagement des gens qui ont vu la vidéo, et le 3e le total récolté en dons.


def test(strat,graphe,budget,number_of_steps,N):
    resultats = []
    liste_init = strat(graphe,budget)
    for _ in range(N):
        etats = boucle(graphe,liste_init,number_of_steps)
        resultats.append(kpis(etats,liste_init))
    return resultats
# Cette fonction renvoie la liste des kpis obtenus sur N tests de la stratégie strat.

# pour générer des listes de kpis obtenus pour 20 tests d'une stratégie on utilise la syntaxe suivante :
 
# print(test(strategie_closeness_dyn,G,budget_campagne_1,168,20))