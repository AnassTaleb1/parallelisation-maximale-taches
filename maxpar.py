import random
from threading import Thread
import time
import networkx as nx
import matplotlib.pyplot as plt


# La classe Disk remplace les variables globales (M1, M2...) :
# disk.read("M1") au lieu de M1, disk.write("M1", 10) au lieu de M1 = 10.
class Disk:
    def __init__(self):
        self.disk = dict()
    def write(self,variable,value):
        self.disk[variable] = value
    def read(self,variable):
        return self.disk[variable]
    def getDisk(self):
        return self.disk
    def setDisk(self,disk):
        self.disk=disk
    def __str__(self):
        s=""
        for k,v in self.disk.items():
            s+=k+" : "+str(v)+","
        s+="\n"
        return s
    

#La classe Task modélise une tache
class Task:
    # Constructeur de la classe Task
    def __init__(self, name, read: list[str], write: list[str]):
        self.name = name
        self.read = read
        self.write = write
        self.runned :bool = False
        self.run :function = None
        self.parent :list = list()

    # Retourne le domaine d'écriture de chaque tâche 
    def getWrite(self):
        return self.write
    
    # Retourne le domaine de lecture de chaque tâche
    def getRead(self):
        return self.read

    # Attribuer pour chaque tache l'ensemble des tâches qui la précède   
    def setParent(self,parents:list['Task']):
        self.parent = parents

    # La méthode start permet de lancer la méthode run de la tâche
    # Et cela seulement après avoir vérifié que tous les prédécesseurs ont été exécuté
    def start(self):
        # On suppose que tous les prédécesseurs n'ont pas encore été exécuté
        parentsRunned = False
        # Tant que les pédécesseurs n'ont pas fini il attend
        while(not parentsRunned):
            parentsRunned=True
            # On vérifie si tous les prédécesseurs ont été exécuté
            for parent in self.parent:
                    parentsRunned = parentsRunned and parent.runned
        # Execute la tâche
        self.run()
        self.runned = True

# Fonction qui vérifie les conditions de Bernstein
def Bernstein(t1: Task, t2: Task):
    intersectionWW = list(set(t1.getWrite()).intersection(t2.getWrite()))
    intersectionRW = list(set(t1.getRead()).intersection(t2.getWrite()))
    intersectionWR = list(set(t1.getWrite()).intersection(t2.getRead()))

    return len(intersectionWW) == 0 and len(intersectionRW) == 0 and len(intersectionWR) == 0 



# La classe TaskSystem modélise le sysètme de tâches et crée un système de parallélisme maximal
class TaskSystem:

    # Contructeur de la classe TaskSystem
    def __init__(self, tasks: list[Task], tPre: dict[str, any]): 

        # Définition de la liste des taches
        self.tasks = tasks
        
        # Définition du dictionnaire de précédence
        self.tPre = tPre

        # Vérification de la non duplication des noms de tâches
        task_names = [task.name for task in tasks]
        if len(task_names) != len(set(task_names)):
            raise Exception("Les noms de tâches doivent être uniques.")
        
        # Vérification de l'existance des tâches dans les prédecesseurs et de la non présence de boucle
        for task_name in tPre.keys():
            if task_name not in task_names:# Si  les keys dictionnaire  n'existe pas dans les taches
                raise Exception(f"La tâche {task_name} n'existe pas.")
            for dep_name in tPre[task_name]: # Si les valeurs des prédecesseurs la tâche n'existe pas dans les tâches
                if dep_name not in task_names:
                    raise Exception(f"La tâche {task_name} n'existe pas.")
                
        # Vérifie la non présence de boucle (de n'importe quelle longueur)
        # Parcours en profondeur : une tâche rencontrée alors qu'elle est
        # encore "en cours de visite" ferme un cycle
        etat = {}  # absent = pas visitée, 1 = en cours, 2 = terminée
        def visiter(nom):
            etat[nom] = 1
            for dep in tPre[nom]:
                if etat.get(dep) == 1:
                    raise Exception(f"La tâche {dep} a une boucle")
                if dep not in etat:
                    visiter(dep)
            etat[nom] = 2
        for task in tasks:
            if task.name not in etat:
                visiter(task.name)
            

        # Vérification du déterminisme du système de départ
        if not self.determine():
            raise Exception("Le système n'est pas déterministe.")
        
        # Initialisation des entrés-sorties
        self.diskInit()


    # Fonction qui crée les champs lecture et ecriture de toutes les tâches
    def diskInit(self):
        self.disk = Disk()
        for task in self.tasks:
            for periph in task.getWrite():
                self.disk.write(periph,1)
            for periph in task.getRead():
                self.disk.write(periph,1)


    # Cette fonction sert à supprimer tous les chemins entre deux tâches si les conditions de bernstein sont vérifiées
    # Elle retourne un dictionnaire qui a comme clé les tâches vers lesquelles elle a un chemin
    def dicoBersteined(self):
        dico = {}
        for t in self.tasks:
           fils = self.getfils(t)
           newfils = set()
           for f in fils:
                    if not Bernstein(t,self.getTask(f)): # On garde la croisement
                        newfils.add(f)
           dico[t.name] = newfils
        return dico
    
    

    # Elle retourne le dictionnaire des parents direct de chaque tâche c-à-d 
    # {key = tâche et value = les pédécesseurs direct  de cette tache}
    def directParentDicoBersteined(self,dicoenf):
        dicoparent = {} # Dictionnaire qui contiendra {key = tâche et value = les parents de cette tâche}
        
        ens:list = list()
        for t in self.tasks:
            ens.append(t.name)
            
        while len(ens) > 0:
            for t in self.tasks:
                if len(dicoenf[t.name]) == 0 and t.name in ens:
                    ens.remove(t.name)
                    dicoparent[t.name] = set()
                    for t2 in self.tasks:
                        if t.name in dicoenf[t2.name]:
                            dicoenf[t2.name].remove(t.name)
                            dicoparent[t.name].add(t2.name)

        return dicoparent
    
    # Elle retourne un dictionnaire qui défini notre système de tâche après parallélisation maximale
    def parallelisation(self):
        return self.directParentDicoBersteined(self.rmvAretesRedondante(self.dicoBersteined()))
    
    # Retourne le système de tâche après parallélisation maximale
    def getparMaxSystem(self):
        dic = self.parallelisation()
        return TaskSystem(self.tasks,dic)
        

    # Cette méthode sert à vérifier si le système en entrée est determiné
    def determine(self):
        for task in self.tasks:
            ensconnu:set = set(self.getParents(task.name ))
            end = set()
            end = ensconnu.union(self.getfils(task))
            end.add(task.name)

            for t in self.tasks:
                if t.name not in end:
                    if not Bernstein(task,t):
                        return False
        return True
    



    # Cette methode renvoi une liste de liste de tâches qui sont dans le même étage dans le graphe après l'affichage
    def etageRun(self,dico2):
        dico = {}
        for t in self.tasks:
            dico[t.name] = []
            for t2 in dico2[t.name]:
                dico[t.name].append(t2)
                
        tasks = []
        for t in self.tasks:
            tasks.append(t.name)
        i = 0
        etages = []
        while(len(dico) > 0):
            
            ens = list()
            for t in tasks:
                if len(dico[t]) == 0:
                    ens.append(t)
            for t in ens:
                tasks.remove(t)
                dico.pop(t)
                for t2 in tasks:
                    if t in dico[t2]:
                        dico[t2].remove(t)
            etages.append(ens)
            i += 1
        return etages
    
    # Attribue à une tâche toutes les tâches qui doivent s'exécuter avant elle
    def __setParents(self,dico):
        for task in self.tasks:
            task.parent = []
        
        for task in self.tasks:     
            for t in self.tasks:
                if task.name in dico[t.name]:
                    t.parent.append(task)


    # Cette méthode exécute les tâches du système en parallélisant 
    # Celles qui peuvent être parallélisées sans tenir compte 
    # de la spécification du parallélisme maximal.
    def runnot(self):
        threads = []
        for task in self.tasks:
            task.runned = False
        self.__setParents(self.tPre)
        for task in self.tasks:
            t = Thread(target = task.start)
            t.start()
            threads.append(t)

        for thred in threads:
            if thred.is_alive():
                thred.join()

    # Retourne pour un nom de tache donnée l'ensemble des noms de 
    # tâches qui doivent s'exécuter avant selon le système de parallélisme maximal
    def getDependencies(self, nomTache: str):
        dicoParMax = self.parallelisation()
        dep = dicoParMax[nomTache]
        for t in dep :
            dep=dep.union(self.getDependencies(t))
        return dep

     # Cette méthode exécute les tâches du système en parallélisant 
     # celles qui peuvent être parallélisées selon la spécification du parallélisme maximal. 
    def run(self):
        threads = []
        # Remise à zéro de l'attribut runned de chaque tâche
        for task in self.tasks:
            task.runned = False
        # Avec parrallelisation Maximale
        self.__setParents(self.parallelisation())

        for task in self.tasks:
            # Un thread pour chaque tâche
            t = Thread(target=task.start)
            t.start()# On lance le thread
            threads.append(t)

        for thred in threads:
            if thred.is_alive():
                thred.join() # On attend que tous les threads soient terminés

    # Cette méthode exécute les tâches du système de façon séquentielle
    # En respectant l’ordre imposé par la relation de précédence
    def runSeq(self):
        # Toutes les tâches sont non executées
        for task in self.tasks:
            task.runned=False
        # Sans parrallélisation Maximale
        self.__setParents(self.tPre)


        tasksrunned = False
        while not tasksrunned:
            tasksrunned = True
            for task in self.tasks:
                parentsRunned = True
                for t in task.parent: # On verifie si les parents sont executés
                    if not t.runned:
                        parentsRunned=False
                # Si les parents sont executés et la tâche n'est pas executée on l'execute
                # Sinon on passe à la tâche suivante
                if parentsRunned and not task.runned:
                    task.start()
                tasksrunned = task.runned and tasksrunned
                
    # Cette méthode affiche le système selon un dictionnaire sous forme d'un graphe
    def draw(self,dico,titre = "Titre " ):
        
        # La liste de noeuds correspond aux tasks
        list_nodes = []
        for task in self.tasks:
            list_nodes.append(task.name)

        # La liste d'arêtes correspond aux couples (précédent, suivant) de chaque tâche
        # Pour chaque tâche, on crée un couple avec chaque tâche présente dans sa liste de précédence
        list_edges = []
        etages = self.etageRun(dico)
        liste = dico
        for task in list_nodes:
            for prec in liste[task]:
                list_edges.append((prec, task))

        # Définition d'un graphe orienté
        G = nx.DiGraph()

        # Ajout des noeuds
        for node in list_nodes:
            G.add_node(node)

        # Ajout des arêtes
        for edge in list_edges:
            G.add_edge(edge[1], edge[0])

        # Disposition des noeuds 
        nx_pos = {}
        
        for liste in etages:
                for task in liste:
                        nx_pos[task] = [ liste.index(task),etages.index(liste)]
                        

        # Affichage des noeuds
        nx.draw_networkx_nodes(G, nx_pos, node_color='white')

        # Affichage des arêtes
        nx.draw_networkx_edges(G, nx_pos, edgelist=list_edges, edge_color='black')

        # Affichage des étiquettes
        nx.draw_networkx_labels(G, nx_pos, font_family='sans-serif')

        # Changer le sens des abcisse
        plt.gca().invert_yaxis()

        # Donner un titre a la fenetre 
        plt.get_current_fig_manager().set_window_title(titre)

        # Donner un titre au graphe
        plt.title("Graphe de tâches")
        plt.show()


    # Fonction qui corrigera les flèches redondantes
    # Elle retourne un dictionnaire qui a comme clé une tache est ses valeurs les tâches vers 
    # Lesquelles elle a un chemin
    # Mais si jamais par exemple on a 1 -> 4 ,  4 -> 6 et 1 -> 6 alors elle va enlever  1->6
    def rmvAretesRedondante(self,dico):
            dicoreturned = {} 
            for t in self.tasks:
                ens = set()
                for fils in dico[t.name]:
                     ens = ens.union(set(dico[fils]))
                dicoreturned[t.name] = set(dico[t.name]) - ens.intersection(set(dico[t.name]))
            return dicoreturned


    # Cette méthode exécute deux fois en parallèles du système de tâches avec le
    # Meme  jeux de valeurs aléatoires pour les variables
    # Elle retourne vrai si les deux exécutions ont le meme résultat sinon faux
    def unTestRnd(self,jeuxValeurs):    
            
            # Initialisation de notre jeux de valeurs  
            for k in self.disk.disk.keys():
                    self.disk.write(k,jeuxValeurs[k])
            self.runnot()
            print(self.disk)

            newExec = {} # Sauvegarde du resultat de l'execution parallèle 1
            # On remet les valeurs initiales de notre jeu de valeurs
            for k,v in self.disk.disk.items():
                newExec[k] = v
            for k in self.disk.disk.keys():
                    self.disk.write(k,jeuxValeurs[k])
            
            self.runnot() # Execution parallèle mais sans être maximale 
            print(self.disk)
            
            return newExec == self.disk.disk # On compare les deux éxécutions parallèles

    # Cette méthode fait plusieurs exécutions de la méthode "unTestRnd" en changeant 
    # à chaque fois le jeu de valeurs
    # Elle renvoie true si toutes les exécutions ont le meme résultat sinon false             
    def detTestRnd(self,iteration):
        response = True
        for i in range(iteration):
            jeuDeVals = {}
            for k in self.disk.disk.keys():
                jeuDeVals[k]=random.randint(0,100)
            response = response and self.unTestRnd(jeuDeVals)
                
        return response


                
    
    # Cette méthode renvoie la différence des temps d'exécution séquentielle et parallele
    def cout(self):
        
        debut = time.time()
        self.run()
        fin = time.time()
        temps1 = fin - debut
        debut = time.time()
        self.runSeq()
        fin = time.time()
        temps2 = fin - debut
        return temps1 - temps2
    
    # Cette méthode renvoie la moyenne de plusieurs exécution de la méthode "coût"
    def ParCost(self,iteration):
        totale = 0
        for i in range(iteration):
            totale += self.cout()

        return totale / iteration
    
    
    # Cette méthode retourne les noms de tâches qui doivent s'exécuter avant une tâche donnée selon le système en entrée
    def getParents(self, nomTache: str):
        ens = set()
        for t in self.tPre[nomTache]:
            ens.add(t)
        for parent in ens :
            ens = ens.union(self.getParents(parent))
        return ens

    # Elle retourne pour une tâche donnée toutes les taches qui vont s'exécuter après cette dernière
    def getfils(self,task:Task):
       
        ens = set()
        for t in self.tasks:
            if task.name in self.tPre[t.name]:
                ens.add(t.name)
                ens=ens.union(self.getfils(t))
        return ens
    
    # Retourne une tâche par son nom
    def getTask(self, name: str):
        for task in self.tasks:
            if task.name == name:
                return task
        return None