from maxpar import * 
import time
from time import sleep
 

# Création d'un disque pour toutes les écriture et les lectures

# Ajout des variables dans mon disque

# Création des tâches
t1 = Task("t1",["M1"],["M4"])
t2 = Task("t2",["M3"],["M1"])
t3 = Task("t3",["M3","M4"],["M5"])
t4 = Task("t4",["M4"],["M2"])
t5 = Task("t5",["M5"],["M5"])
t6 = Task("t6",["M1","M2"],["M4"])

# Création d'un systeme de tache
s1:TaskSystem = TaskSystem([t1,t2,t3,t4,t5,t6],
{"t1":[], "t2":["t1"], "t3":["t1"], "t4":["t2"], "t5":["t3","t4"], "t6":["t3", "t4"]})


# Disk est un objet donc il passe par référence (adresse memoire)
disk = s1.disk


def runT1():
    #sleep(1)
    M1,M4 = disk.read("M1"),disk.read("M4")
    M4 += M1
    disk.write("M4",M4)
    
def runT2():
    #sleep(1)
    M3 = disk.read("M3")
    M4 = disk.read("M4")
    M1 = disk.read("M1")
    
    M1 += M3 + M4
    disk.write("M1",M1)
   

def runT3():
    #sleep(1)
    M3,M4,M5 = disk.read("M3"),disk.read("M4"),disk.read("M5")
    
    M5 += M3 + M4
    disk.write("M5",M5)

def runT4():
    #sleep(1)
    M4 = disk.read("M4")
    M2 = M4
    #sleep(0.5)
    disk.write("M2",M2)

def runT5():
    M5 = disk.read("M5")
    #sleep(1)
    M5 += M5
    disk.write("M5",M5)

    
def runT6():
    M1 = disk.read("M1")
    #sleep(1)
    M4 = M1
    disk.write("M4",M4)
    #sleep(0.5)

    M2 = disk.read("M2")
    M4 += M2
    disk.write("M4",M4)

    
     

t1.run = runT1
t2.run = runT2
t3.run = runT3
t4.run = runT4
t5.run = runT5
t6.run = runT6



dico = s1.dicoBersteined()
# Retour de dicoBersteined
print ("DicoBersteined")
for k, v in dico.items():
    print(k, v)
dico = s1.rmvAretesRedondante(s1.dicoBersteined())

# Retour de rmvAretesRedondante
print ("rmvAretesRedondante")
for k, v in dico.items():
    print(k, v)
dico = s1.directParentDicoBersteined(s1.rmvAretesRedondante(s1.dicoBersteined()))

# Retour de directParentDicoBersteined
print ("directParentDicoBersteined")
for k, v in dico.items():
    print(k, v)

dico = s1.parallelisation()
# Retour de parallélisation
print ("Parallelisation")
for k, v in dico.items():
    print(k, v)

# Ainsi on effectue la parallélisation

for i in range(1,6):
    s1.disk.write("M" + str(i), 1)

# Execution Sequentielle
print("Exécution séquentielle")
print(s1.disk)
s1.runSeq()
print(s1.disk)

for i in range(1,6):
    s1.disk.write("M" + str(i) , 1)




# Execution en Parallèle
print("Exécution en parallèle")
print(s1.disk)
s1.run()
print(s1.disk)

# Affichage  avant parralelisation
print("avant parralelisation")
s1.draw(s1.tPre,"Avant Parrallelisation")

# Affichage  apres parralelisation
print("Apres parralelisation")
s1.draw(s1.parallelisation(),"Apres Parrallelisation")


# Exemple de Système non détérministe (ce qui n'est pas toujours le cas)
# s2:TaskSystem = TaskSystem([t1,t2,t3,t4,t5,t6],
# {"t1":[],"t2":["t1"],"t3":["t1"],"t4":["t2","t3"],"t5":["t3"],"t6":["t2","t3"]})
# s2.draw(s2.tPre,"Avant Parrallelisation")
# Test randomise de determinisme 
print("Test randomise de determinisme")

# disk = s2.disk

jeuxval = {"M1":1,"M2":1,"M3":1,"M4":1,"M5":1}

rep = True
for i in range (1):
   rep = rep and s1.unTestRnd(jeuxval)

if  rep :
        print("Le système est detérministe")
else:
        print("Le système n'est pas detérministe")


if  s1.detTestRnd(1) :
        print("Le système est detérministe")
else:
        print("Le système n'est pas detérministe")


# Test de cout de parralelisation

print("Test de cout de parrallélisation en cours")
print("Cout de parallelisation ==> ", s1.ParCost(10))