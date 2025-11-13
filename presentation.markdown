# 🎮 Link Brows Game

## 🧩 Présentation du code

Le projet **Link Brows Game** est un petit jeu de plateforme rétro développé avec la bibliothèque **[Pyxel](https://github.com/kitao/pyxel)**, un moteur de jeux en pixel art.  

Le fichier `main.py` contient plusieurs classes essentielles :

- **`Player`** : gère le personnage du joueur, ses déplacements (gauche, droite, saut), la gravité, les collisions avec le décor et les animations d’attente.
- **`Ennemi`** : définit les ennemis du jeu, leurs déplacements automatiques et leur animation de saut.
- **`Explosion`** : affiche une courte animation d’explosion lorsqu’un ennemi est détruit.
- **`Jeu`** : orchestre la logique générale (initialisation, mise à jour, affichage, collisions, vies et victoire).

Le jeu s’appuie sur un fichier de ressources **`1.pyxres`** (images, tileset, sons) chargé au démarrage par Pyxel.

---

## 🕹️ Mode d’emploi

### 🎯 Objectif
Atteindre la **porte de sortie** pour remporter la partie, tout en **évitant les ennemis**.  
Si le joueur perd toutes ses vies, le jeu se réinitialise automatiquement.

---

### 🧠 Commandes

| Touche | Action |
|:-------|:--------|
| **←** | Aller à gauche |
| **→** | Aller à droite |
| **↑** ou **Espace** | Sauter |
| **E** | Interagir avec la porte pour gagner |
| **Entrée (Return)** | Redémarrer la partie |
| **P** | Faire apparaître/disparaître une explosion *(debug)* |

---

### ❤️ Règles du jeu
- Le joueur commence avec **3 vies**.  
- Entrer en collision avec un **ennemi** fait perdre une vie.  
- Si toutes les vies sont perdues → **Game Over**, le jeu se réinitialise.  
- Quand le joueur est proche de la **porte** et appuie sur **E**, il gagne la partie avec le message *VICTOIRE !!!*.

---

### 🧱 Détails techniques
- Le décor est affiché à partir d’une **tilemap Pyxel** (`pyxel.bltm`).
- Les collisions sont calculées en fonction des **tiles solides**, **escaliers** et du **sol**.  
- Le système de **gravité** et de **saut** repose sur une vitesse verticale ajustée à chaque frame.  
- Les **animations d’attente** et **spéciales** du joueur se déclenchent après un certain temps d’inactivité.

---

### Bonne partie !
