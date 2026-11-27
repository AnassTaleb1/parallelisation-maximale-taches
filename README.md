# Parallélisation maximale automatique

Bibliothèque Python qui prend un système de tâches et calcule automatiquement sa parallélisation maximale. Projet réalisé à trois dans le cadre du module de systèmes d'exploitation.

## Introduction

Un système de tâches, c'est un ensemble de tâches avec des contraintes de précédence (telle tâche doit finir avant telle autre). Certaines de ces contraintes ne sont pas nécessaires : si deux tâches ne lisent ni n'écrivent les mêmes variables, elles peuvent s'exécuter en même temps. Notre bibliothèque repère ces cas avec les conditions de Bernstein et construit le système équivalent qui a le maximum de parallélisme.

## Objectifs

- Obtenir le système de tâches de parallélisme maximal à partir des tâches en entrée.
- Exécuter le système de façon séquentielle, en respectant les contraintes de précédence.
- Exécuter le système en parallèle, en respectant aussi les contraintes de précédence.

## Résultat

Le même système de 6 tâches, avant puis après parallélisation maximale :

| Avant | Après |
|---|---|
| ![Avant la parallélisation](docs/images/avant-parallelisation.png) | ![Après la parallélisation](docs/images/apres-parallelisation.png) |

Les exécutions séquentielle et parallèle donnent bien les mêmes valeurs finales sur le disque.

Le support de la présentation est dans [`docs/Presentation_SYE.pdf`](docs/Presentation_SYE.pdf).

## Répartition du travail

- **Anass** : la construction globale du système de tâches, et quelques méthodes auxiliaires utilisées pour planifier le parallélisme, vérifier les dépendances et exécuter les tâches.
- **Karim** : tout ce qui touche au mécanisme d'exécution (contraintes avant le démarrage, exécution parallèle, exécution séquentielle...) et les fonctions qui vont avec.
- **Ibrahima** : la modélisation et l'optimisation du système, avec les fonctions qui permettent de représenter les solutions sous forme de schémas, et la gestion des tests randomisés de déterminisme.

## Les fichiers

- [`maxpar.py`](maxpar.py) : la bibliothèque de parallélisation maximale
- [`test.py`](test.py) : un exemple de système de 6 tâches, avec les tests
- [`requirements.txt`](requirements.txt) : les bibliothèques nécessaires

## Lancer le projet

Il faut Python 3 et deux bibliothèques, `networkx` et `matplotlib` (pour dessiner les graphes) :

```
pip install -r requirements.txt
python test.py
```

`test.py` affiche les étapes du calcul dans le terminal, puis ouvre deux fenêtres avec les graphes (avant et après parallélisation). Il faut fermer la première fenêtre pour voir la seconde.

### Un petit exemple d'utilisation

```python
from maxpar import Task, TaskSystem

# Chaque tâche : un nom, les variables lues, les variables écrites
t1 = Task("t1", ["M1"], ["M2"])
t2 = Task("t2", ["M1"], ["M3"])
t3 = Task("t3", ["M2", "M3"], ["M4"])

# Le dictionnaire donne, pour chaque tâche, les tâches qui la précèdent
systeme = TaskSystem([t1, t2, t3], {"t1": [], "t2": ["t1"], "t3": ["t2"]})
disk = systeme.disk

# Ce que fait chaque tâche
t1.run = lambda: disk.write("M2", disk.read("M1") + 1)
t2.run = lambda: disk.write("M3", disk.read("M1") * 2)
t3.run = lambda: disk.write("M4", disk.read("M2") + disk.read("M3"))

print(systeme.parallelisation())
# {'t3': {'t2', 't1'}, 't1': set(), 't2': set()}  -> t1 et t2 deviennent indépendantes

disk.write("M1", 10)
systeme.run()   # exécution en parallèle
print(disk)     # M2 : 11, M1 : 10, M3 : 20, M4 : 31
```

Le système est refusé avec une erreur si deux tâches ont le même nom, si une dépendance pointe vers une tâche qui n'existe pas, s'il y a une boucle dans les dépendances, ou s'il n'est pas déterministe.

## Les principales méthodes

Dans la présentation nous n'avons pas pu détailler toutes les fonctions (le contenu devait rester épuré). Voici ce que fait chacune :

- `determine()` : vérifie que le système en entrée est déterministe, en appliquant les conditions de Bernstein à chaque couple de tâches qui ne sont pas reliées par un chemin.
- `getfils(task)` : pour une tâche donnée, retourne toutes les tâches vers lesquelles elle a un chemin.
- `dicoBersteined()` : supprime les chemins entre deux tâches quand les conditions de Bernstein sont vérifiées. Elle retourne un dictionnaire où chaque clé est une tâche et chaque valeur l'ensemble des tâches vers lesquelles elle a un chemin. C'est en quelque sorte la matrice des chemins, sans les chemins qui ne sont pas nécessaires.
- `rmvAretesRedondante(dico)` : enlève les flèches redondantes. Par exemple, si on a 1 → 3 et 3 → 5, alors 1 → 5 est supprimée car elle est déjà implicite.
- `directParentDicoBersteined(dico)` : retourne un dictionnaire qui contient, pour chaque tâche, ses parents directs.
- `parallelisation()` : enchaîne les trois méthodes précédentes et retourne le système de tâches après parallélisation maximale.
- `Task.setParent(parents)` : définit les tâches parentes d'une tâche.
- `Task.start()` : la tâche ne démarre que lorsque tous ses prédécesseurs ont été exécutés, ce qui garantit le respect des dépendances.
- `runSeq()` : exécute les tâches une par une, chacune seulement quand ses parents ont fini. Même si des tâches pourraient tourner en parallèle, elles sont exécutées en séquentiel.
- `run()` : donne à chaque tâche ses prédécesseurs selon le parallélisme maximal, puis lance toutes les tâches en même temps. Chacune est un thread qui attend que ses parents aient fini avant de s'exécuter.

## Test randomisé de déterminisme

Cette fonctionnalité teste plusieurs exécutions parallèles du système avec des valeurs aléatoires pour les variables. Si, pour un même jeu de valeurs, deux exécutions donnent des résultats différents, alors le système n'est pas déterministe.

- `unTestRnd(jeuxValeurs)` compare deux exécutions d'un même jeu de valeurs.
- `detTestRnd(iteration)` appelle `unTestRnd` `iteration` fois, avec des valeurs différentes à chaque fois. Si une seule exécution échoue, elle renvoie `False`. Elle n'utilise pas la parallélisation maximale.

## Coût du parallélisme

Cette fonctionnalité compare le temps d'exécution séquentiel et le temps d'exécution parallèle.

- `cout()` renvoie la différence (temps parallèle moins temps séquentiel) sur une exécution.
- `ParCost(iteration)` en fait la moyenne sur plusieurs exécutions.

Un résultat négatif veut dire que le parallèle est plus rapide. Nous avons testé deux cas :

- **Avec `sleep()` dans les tâches**, pour simuler des tâches qui prennent du temps, comme dans un vrai système : environ -2,82 secondes. La parallélisation fait gagner du temps.
- **Sans `sleep()`** : environ +0,014 seconde. Ici le parallèle est un peu plus lent. Ce n'est pas surprenant : quand les tâches sont presque instantanées, créer les threads coûte plus que ce qu'on gagne.

Ces chiffres sont ceux que nous avons mesurés sur nos machines, ils varient d'une exécution et d'un ordinateur à l'autre.

## Limites

- `Task.start()` attend ses parents avec une boucle active, qui occupe le processeur. Un mécanisme comme `threading.Event` serait plus propre.
- L'état du « disque » est un simple dictionnaire : c'est suffisant pour la simulation, mais il n'y a pas de vraies entrées-sorties.

## Difficultés rencontrées

La répartition des variables entre les tâches nous a posé problème. C'est ce qui nous a amenés à créer la classe `Disk`, une petite base de données où les tâches lisent et écrivent leurs variables au lieu d'utiliser des variables globales.
