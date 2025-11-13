
import pyxel, random

class Player:
    def __init__(self,x, y, jeu):
        self.x = x
        self.y = y
        self.jeu = jeu
        self.vx = 3
        self.is_right = True
        self.etat_attente = True
        self.animation_timer_attente = 0
        self.animation_frame_attente = 0
        self.animation_frame_speciale = 0
        self.speciale_animation = 0
        self.speciale_animation_declanche = False
        self.animation_speciale_declanchement = self.recharger_timer()

        # gravité / saut
        self.gravity = 0.4             # accélération gravitationnelle 
        self.velocity_y = 0.0          # vitesse verticale actuelle 
        self.on_ground = False         # collision sol
        self.force_saut = -4.5         # impulsion de saut 

        # définition des tiles selon uv (u,v)
        self.SOLID_TILES = {(0,1),(1,1),(2,1),(3,1),(4,1),(1,4),(2,4),(6,3),(7,3)}
        self.STAIR_DESC = (5,1)   # diagonale descendant gauche->droite
        self.STAIR_ASC  = (6,1)   # diagonale montant gauche->droite

        self.COLLIDERS = set()     # si utilisation externe : peut contenir uv de collisions
        self.special_colliders = set()

    def recuperer_tile_uv(self, tx, ty):
        """Retourne (u,v) des tileset pour la case (tx,ty) de la tilemaps[0].
        Gère plusieurs APIs possibles de pyxel.tilemaps[]"""
        tilemap = pyxel.tilemaps[0]
        tile = tilemap.pget(tx, ty)
        if tile is None:
            return None
        if isinstance(tile, tuple) and len(tile) >= 2:
            return (tile[0], tile[1])
        if isinstance(tile, int):
            # décodage commun : u = idx % 16, v = idx // 16 (tileset width 16)
            return (tile % 16, tile // 16)
        return None

    def is_solid_at(self, x, y):
        """Vérifie si une position pixel contient une tile solide."""
        tx = int(x) // 8
        ty = int(y) // 8
        uv = self.recuperer_tile_uv(tx, ty)
        return uv in self.SOLID_TILES if uv else False

    def update(self):
        # état attente (touches maintenues)
        self.etat_attente = not any(pyxel.btn(k) for k in [pyxel.KEY_LEFT, pyxel.KEY_RIGHT, pyxel.KEY_UP, pyxel.KEY_SPACE]) and self.on_ground

        # animations d'attente
        if not self.animation_timer_attente == self.animation_speciale_declanchement and not self.speciale_animation_declanche:
            self.animation_timer_attente = ((self.animation_timer_attente + 1)) % 400
            self.animation_frame_attente = (self.animation_timer_attente // 15) % 3
            self.speciale_animation_declanche = False
        else:
            self.speciale_animation_declanche = True
            self.speciale_animation += 1
            self.animation_frame_speciale = (self.speciale_animation // 15) % 2
            if self.speciale_animation > 80:
                self.speciale_animation_declanche = False
                self.animation_timer_attente = 0
                self.animation_speciale_declanchement = self.recharger_timer()
                self.speciale_animation = 0

        # déplacement horizontal avec collisions
        if pyxel.btn(pyxel.KEY_LEFT):
            new_x = self.x - self.vx
            # Vérifie collision sur les bords gauches (haut et bas du sprite)
            if not self.is_solid_at(new_x, self.y + 1) and not self.is_solid_at(new_x, self.y + 6):
                self.x = max(-1, new_x)
                self.is_right = False
                self.jeu.mise_a_jour_camera()
                
        if pyxel.btn(pyxel.KEY_RIGHT):
            new_x = self.x + self.vx
            # Vérifie collision sur les bords droits (haut et bas du sprite)
            if not self.is_solid_at(new_x + 5, self.y + 1) and not self.is_solid_at(new_x + 5, self.y + 6):
                max_x = self.jeu.largeur_map - 7 if hasattr(self.jeu, "largeur_map") else pyxel.width - 7
                self.x = min(new_x, max_x)
                self.is_right = True
                if hasattr(self.jeu, "mise_a_jour_camera"):
                    self.jeu.mise_a_jour_camera()

        # saut déclenché (uniquement quand on est au sol)
        if any(pyxel.btnp(k) for k in [pyxel.KEY_UP, pyxel.KEY_SPACE]) and self.on_ground:
            self.saut()

        # applique gravité
        self.velocity_y += self.gravity
        if self.velocity_y > 4:
            self.velocity_y = 4

        new_y = self.y + self.velocity_y

        # collision au-dessus (si tête heurte)
        if self.velocity_y < 0:
            # Vérifie le haut du sprite (2 points)
            if self.is_solid_at(self.x + 2, new_y) or self.is_solid_at(self.x + 5, new_y):
                self.velocity_y = 0
                # Aligne sur la grille de tiles
                new_y = ((int(new_y) // 8) + 1) * 8
        
        # collision en bas (sol et escaliers)
        self.on_ground = False
        if self.velocity_y >= 0:
            foot_y = new_y + 8
            # Teste 3 points au niveau des pieds
            for x_offset in [2, 4, 6]:
                test_x = self.x + x_offset
                tx = int(test_x) // 8
                ty = int(foot_y) // 8
                uv = self.recuperer_tile_uv(tx, ty)
                
                if uv and uv in self.SOLID_TILES:
                    # Blocs solides : aligne sur la grille
                    new_y = ty * 8 - 8
                    self.velocity_y = 0
                    self.on_ground = True
                    break
                elif uv == self.STAIR_DESC:
                    # Escalier descendant
                    local_x = int(test_x) % 8
                    stair_y = ty * 8 + local_x - 8
                    if foot_y >= ty * 8 + local_x:
                        new_y = stair_y
                        self.velocity_y = 0
                        self.on_ground = True
                        break
                elif uv == self.STAIR_ASC:
                    # Escalier montant
                    local_x = int(test_x) % 8
                    stair_y = ty * 8 + (7 - local_x) - 8
                    if foot_y >= ty * 8 + (7 - local_x):
                        new_y = stair_y
                        self.velocity_y = 0
                        self.on_ground = True
                        break
        
        self.y = max(0, min(new_y, self.jeu.ecran_hauteur - 8))

    def right(self) -> None:
        # conservée pour compatibilité (mais update gère les touches maintenant)
        self.x = min(self.x + self.vx, getattr(self.jeu, "largeur_map", self.x + self.vx))
        self.jeu.mise_a_jour_camera() if hasattr(self.jeu, "mise_a_jour_camera") else None

    def left(self) -> None:
        self.x = max(self.x - self.vx, 0)
        self.jeu.mise_a_jour_camera() if hasattr(self.jeu, "mise_a_jour_camera") else None

    def saut(self) -> None:
        if self.on_ground:
            self.velocity_y = self.force_saut
            self.on_ground = False

    def recharger_timer(self):
        return random.randint(20,400)
    
    def draw(self):
        direction = 8 if self.is_right else -8

        if self.etat_attente:
            if not self.speciale_animation_declanche:
                pyxel.blt(self.x, self.y, 0, (self.animation_frame_attente * 8), 88, direction, 8, pyxel.COLOR_DARK_BLUE)
            else:
                pyxel.blt(self.x, self.y, 0, 16 + (self.animation_frame_speciale * 8), 80, direction, 8, pyxel.COLOR_DARK_BLUE)
        
        else:
            pyxel.blt(self.x, self.y, 0, 0, 80, direction, 8, pyxel.COLOR_DARK_BLUE)

class Explosion:
    def __init__(self, x, y, jeu):
        self.x = x
        self.y = y
        self.jeu = jeu
        self.timer = 0

    def update(self):
        self.timer += 1
        self.animation_frame = self.timer // 10
        if self.timer > 30:
            self.jeu.explosions.remove(self)
    
    def draw(self):
        pyxel.blt(self.x, self.y, 0, 16 - (self.animation_frame * 8), 56, 8, 8, pyxel.COLOR_DARK_BLUE)

class Jeu:
    def __init__(self):
        self.ecran_hauteur, self.ecran_largeur = 128, 128
        pyxel.init(self.ecran_hauteur, self.ecran_largeur, "Link Brows Game") 
        pyxel.load("1.pyxres")
        self.vies = 3
        self.position_depart = (10, 50)  # par exemple, ton point de départ à gauche
        self.player = Player(*self.position_depart, self)
        self.player = Player(10,50, self)
        self.ennemis = [Ennemi(20, 25, self),Ennemi(80,56, self)]
        self.explosions = []
        self.porte = (5, 25)  # position X,Y de la porte
        self.victoire = False   # état du jeu : pas encore gagné
        pyxel.mouse(True) 
        pyxel.run(self.update, self.draw)
        


        
    def mise_a_jour_camera(self):
        pass

    def reinitialiser_jeu(self):
        self.vies = 3
        self.player.x, self.player.y = self.position_depart
        self.ennemis = [Ennemi(20, 33, self), Ennemi(80, 56, self)]

    def perdre_vie(self):
        self.vies -= 1
        if self.vies > 0:
            # replacer le joueur à la position de départ
            self.player.x, self.player.y = self.position_depart
        else:
            # GAME OVER : reset complet
            self.reinitialiser_jeu()

    def update(self):
        self.player.update()
        for ennemi in self.ennemis: 
            ennemi.update()
        
        # --- Vérifie si le joueur atteint la porte ---
        if (abs(self.player.x - self.porte[0]) < 8 and abs(self.player.y - self.porte[1]) < 8):
            if pyxel.btnp(pyxel.KEY_E):  # appui sur E
                self.victoire = True


        # --- Vérification collision joueur / ennemi ---
        if self.collision(self.player, ennemi):
            self.perdre_vie()

        for explosion in self.explosions:
            explosion.update()

    def collision(self, joueur, ennemi):
        """Collision AABB simple entre joueur et ennemi."""
        return (joueur.x < ennemi.x + 8 and
                joueur.x + 8 > ennemi.x and
                joueur.y < ennemi.y + 8 and
                joueur.y + 8 > ennemi.y)



    def draw(self):
        pyxel.cls(5)
        pyxel.bltm(0,0,0,0,0,16*8,16*8)
        self.player.draw()
        for i in self.ennemis: 
            i.draw()
        for explosion in self.explosions :
            explosion.draw()
        pyxel.text(5, 5, f"Vies: {self.vies}", pyxel.COLOR_BLACK)
        
        # --- Dessine la porte depuis le tileset ---
        # 0 = banque d’image, puis coordonnées (u,v) dans ton tileset
        # Exemple : si ta porte est à la position (32, 64) dans le fichier .pyxres :
        pyxel.blt(self.porte[0], self.porte[1], 0, 13, 49, 8, 8, pyxel.COLOR_BLACK)

        # --- Dessine la porte depuis ton fichier .pyxres ---
        BANK = 0   # banque d’image (souvent 0)
        U = 13     # coordonnée u (en pixels) de la porte dans ton .pyxres
        V = 49     # coordonnée v (en pixels) de la porte dans ton .pyxres
        pyxel.blt(self.porte[0], self.porte[1], BANK, U, V, 8, 8, pyxel.COLOR_BLACK)

        # --- Affiche la touche "E" au-dessus de la porte ---
        pyxel.text(self.porte[0] + 2, self.porte[1] - 8, "E", pyxel.COLOR_WHITE)


        # --- Si le joueur a gagné ---
        if self.victoire:
            pyxel.cls(pyxel.COLOR_BLACK)
            texte_victoire = "VICTOIRE !!!"
        
            # Calcul centré sur l'écran
            x_victoire = (self.ecran_largeur - len(texte_victoire) * 4) // 2
    
            pyxel.text(x_victoire, 45, texte_victoire, pyxel.COLOR_YELLOW)
    
            # Appuie sur Entrée pour relancer
        if pyxel.btnp(pyxel.KEY_RETURN):
            self.reinitialiser_jeu()

        return




class Ennemi:
    def __init__(self,x,y, jeu):
        self.x = x
        self.y = y
        self.animation_timer = 0
        self.animation_frame = 0
        self.saut_timer = 0
        self.y_saut = 0
        self.vitesse = random.choice([1, 2])
        self.direction = random.choice([-1, 1])
        self.jeu = jeu
        self.visible = True

    def saut_animation(self):
        if self.animation_frame == 3:
            self.saut_timer = (self.saut_timer + 1) % 12
            t = self.saut_timer / 12.0
            return int(-6 * (1 - (2*t - 1)**2))
        else:
            self.saut_timer = 0
            return 0
    
    def deplacement(self):
        self.x += self.vitesse * self.direction
        if self.x <= 0:
            self.x = 0
            self.direction = 1
        elif self.x >= pyxel.width - 8:
            self.x = pyxel.width - 8
            self.direction = -1
    
    def update(self):
        self.animation_timer = (self.animation_timer + 1) % 10
        if self.animation_timer == 0:
            self.animation_frame = (self.animation_frame + 1) % 4
        self.deplacement()
        self.y_saut = self.saut_animation()

        if pyxel.btnp(pyxel.KEY_P):
            self.jeu.explosions.append(Explosion(self.x, self.y, self.jeu)) if self.visible else None
            self.visible = not self.visible

    def draw(self):
        pyxel.blt(self.x, self.y + self.y_saut, 0, 64 - (self.animation_frame * 8), 88, -self.direction * 8, 8, pyxel.COLOR_DARK_BLUE) if self.visible else None
        
if __name__ == "__main__":
    Jeu()