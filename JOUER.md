# Jouer à DQ9 Extended sur PC et Mac

DQ9 Extended est une extension de Dragon Quest IX créée par
[damien080505](https://github.com/damien080505/DQ9-Extended). Ce projet la fait
tourner comme un vrai jeu PC et Mac (pas un émulateur) : grand écran, 60 images
par seconde, caméra libre, souris, manette.

*English below: [Playing in English](#playing-in-english).*

## 1. Ce qu'il te faut

- **Ta propre cartouche de Dragon Quest IX, version européenne**, copiée en
  fichier ROM (`.nds`). Ce projet ne fournit pas le jeu. Pour copier ta
  cartouche, il faut une DSi ou une 3DS avec
  [GodMode9i](https://github.com/DS-Homebrew/GodMode9i).
- **Windows 10 ou 11 (64 bits)**, ou **un Mac sous macOS 13 ou plus récent**.

Seule la ROM **européenne** fonctionne pour l'instant (celle en anglais,
français, allemand, espagnol et italien). Pas la ROM américaine ni la
japonaise.

## 2. Créer ta ROM DQ9 Extended

Transforme ta ROM européenne en ROM **DQ9 Extended v1.0.2** avec l'installateur
de DQ9 Extended. Le plus simple :
[l'installateur en ligne](https://damien080505.github.io/DQ9-Extended/). Tout
se passe dans ton navigateur et ta ROM n'est envoyée nulle part. Sur Windows,
il y a aussi l'installateur `DQ9 Extended Patcher.exe` (voir
[la page de DQ9 Extended](https://github.com/damien080505/DQ9-Extended)).

Tu obtiens un fichier `.nds` de 512 Mo : c'est lui que le jeu va te demander.

## 3. Télécharger le jeu

Va sur la [dernière version](https://github.com/Jiplay/DQ9Recompiled/releases/latest)
et télécharge le fichier qui correspond à ton ordinateur :

| Ton ordinateur | Fichier |
| --- | --- |
| Windows | `DQ9Extended-…-win-amd64.zip` |
| Mac avec puce Apple (M1, M2, M3, M4…) | `DQ9Extended-…-mac-arm64.dmg` |
| Mac avec processeur Intel | `DQ9Extended-…-mac-amd64.dmg` |

Pour savoir quel Mac tu as : menu Pomme → **À propos de ce Mac**, ligne
« Puce » (Apple) ou « Processeur » (Intel).

## 4. Premier lancement

### Windows

1. Fais un clic droit sur le `.zip` → **Extraire tout**, puis ouvre le dossier
   extrait (ne lance pas le jeu depuis l'intérieur du `.zip`).
2. Double-clique sur `DQ9Extended.exe`.
3. Si Windows affiche « Windows a protégé votre ordinateur », clique sur
   **Informations complémentaires**, puis **Exécuter quand même**. Ce message
   apparaît pour tout programme qui n'est pas signé par un éditeur payant.

### Mac

1. Ouvre le `.dmg` et glisse **DQ9Extended** dans le dossier
   **Applications**.
2. Ouvre DQ9Extended depuis Applications. La première fois, macOS refuse de
   l'ouvrir : va dans **Réglages Système → Confidentialité et sécurité**,
   descends jusqu'au message sur DQ9Extended et clique sur
   **Ouvrir quand même**. Ce message apparaît pour toute application qui n'est
   pas notarisée par Apple (c'est payant).

### Choisir ta ROM

Le jeu te demande ta ROM : choisis le fichier DQ9 Extended créé à l'étape 2.
Il la prépare (quelques secondes) et s'en souvient : tu n'auras plus à la
choisir, et tu peux ensuite déplacer ou supprimer le `.nds`.

Si le jeu te dit que ta ROM n'est pas la bonne, son message explique quoi
faire (ROM sans Extended, ancienne version d'Extended, autre région).

## 5. Tes sauvegardes

Le jeu sauvegarde comme sur DS (à l'église). Tes sauvegardes sont ici :

| | Dossier |
| --- | --- |
| Windows | `Documents\DQ9Extended\saves\DQ9Extended.sav` |
| Mac | `~/Library/Application Support/DQ9Extended/saves/DQ9Extended.sav` |

Sur Mac, pour ouvrir ce dossier : dans le Finder, menu **Aller → Aller au
dossier…**, puis colle `~/Library/Application Support/DQ9Extended`.

**Reprendre une partie existante** (émulateur, linker, DQ9Recompiled) : ferme
le jeu, copie ton fichier `.sav` dans le dossier `saves`, renomme-le
`DQ9Extended.sav` (en remplaçant celui qui s'y trouve), puis relance le jeu.

**Fais des copies de secours** de ce dossier de temps en temps : c'est une
première version.

## 6. Commandes

| DS | Clavier | Manette |
| --- | --- | --- |
| Croix directionnelle | Flèches | Croix ou stick gauche |
| A (valider) | Z | Bouton de droite |
| B (annuler, texte instantané) | X | Bouton du bas |
| X (menu) | S | Bouton du haut |
| Y | A | Bouton de gauche |
| L / R (tourner la caméra) | Q / W | Gâchettes L / R |
| Start | Entrée | Start |
| Select | Retour arrière | Select / Back |

- **Souris** : l'écran du bas est l'écran tactile ; un clic choisit dans les
  menus, la molette zoome.
- **Plein écran** : Alt+Entrée. **Avance rapide** : maintenir Tab.
- **Sauvegardes rapides** : F1 à F12 chargent, Maj+F1 à F12 sauvegardent.
- **Options** (affichage, 60 images/s, langue, touches…) : directement dans
  les menus du jeu.

## 7. Mises à jour

Au démarrage, le jeu vérifie s'il existe une nouvelle version et te la propose
sur l'écran titre. Quand DQ9 Extended sort une nouvelle version, ce jeu est mis
à jour pour elle.

## 8. Un problème ?

Ouvre un ticket sur
[github.com/Jiplay/DQ9Recompiled/issues](https://github.com/Jiplay/DQ9Recompiled/issues)
(un compte GitHub gratuit suffit). Dis ce que tu faisais et joins le dernier
fichier du dossier `logs` :

- Windows : le dossier `logs` à côté de `DQ9Extended.exe` ;
- Mac : `~/Library/Application Support/DQ9Extended/logs`.

Pour un problème dans le contenu d'Extended lui-même (quête, objet, texte),
vois [le projet DQ9 Extended](https://github.com/damien080505/DQ9-Extended).

## Crédits

- **DQ9 Extended** : [damien080505](https://github.com/damien080505/DQ9-Extended),
  avec son accord pour ce projet.
- **DQ9Recompiled** : [birabittoh](https://github.com/birabittoh/DQ9Recompiled),
  sur lequel ce projet est construit.
- [ndsrecomp](https://github.com/mstan/ndsrecomp),
  [melonDS](https://melonds.kuribo64.net/),
  [dqix-decomp](https://github.com/dqix/dqix-decomp).

Projet de fans, non officiel, sans lien avec Square Enix ni Nintendo. Il ne
contient pas le jeu : il faut posséder la cartouche.

---

## Playing in English

DQ9 Extended is an expansion of Dragon Quest IX by
[damien080505](https://github.com/damien080505/DQ9-Extended). This project runs
it as a native PC and Mac game.

1. **You need** your own **European** Dragon Quest IX cartridge, dumped to a
   `.nds` file (for example with
   [GodMode9i](https://github.com/DS-Homebrew/GodMode9i) on a DSi or 3DS), and
   Windows 10/11 (64-bit) or macOS 13 or later. The US and Japanese ROMs do
   not work yet.
2. **Make the DQ9 Extended v1.0.2 ROM** with
   [Extended's online installer](https://damien080505.github.io/DQ9-Extended/).
3. **Download** the game from the
   [latest release](https://github.com/Jiplay/DQ9Recompiled/releases/latest):
   `win-amd64.zip` for Windows, `mac-arm64.dmg` for Apple-chip Macs,
   `mac-amd64.dmg` for Intel Macs.
4. **First launch.** Windows: extract the zip, run `DQ9Extended.exe`; on
   "Windows protected your PC" click **More info → Run anyway**. Mac: drag
   the app to Applications and open it; when macOS blocks it, go to **System
   Settings → Privacy & Security** and click **Open Anyway**. Then select
   your Extended ROM; the game remembers it.
5. **Saves** are in `Documents\DQ9Extended\saves` (Windows) or
   `~/Library/Application Support/DQ9Extended/saves` (Mac). To continue an
   existing game, close the game and put your `.sav` there as
   `DQ9Extended.sav`. Back the folder up now and then.
6. **Problems**: open an issue at
   [github.com/Jiplay/DQ9Recompiled/issues](https://github.com/Jiplay/DQ9Recompiled/issues)
   with the newest file from `logs` (next to the `.exe` on Windows,
   `~/Library/Application Support/DQ9Extended/logs` on Mac).

The game checks for updates at startup and offers them on the title screen.
Fan project, not affiliated with Square Enix or Nintendo; it does not contain
the game.
