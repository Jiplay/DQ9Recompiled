# Jouer à Starflight

**Starflight**, c'est [DQ9 Extended](https://github.com/damien080505/DQ9-Extended) (de damien080505)
en vrai jeu PC et Mac : grand écran, 60 images/s, caméra libre, manette.

*English: [Playing in English](#playing-in-english).*

## 1. Il te faut

- **Ta ROM européenne de Dragon Quest IX** (`.nds`), copiée de ta cartouche
  (avec [GodMode9i](https://github.com/DS-Homebrew/GodMode9i) sur DSi ou 3DS).
  Ce projet ne fournit pas le jeu. Les ROM américaine et japonaise ne
  marchent pas.
- **Windows 10/11 (64 bits)** ou **macOS 13+**.

## 2. Installer

Télécharge la [dernière version](https://github.com/Jiplay/Starflight/releases/latest) :

| Ton ordinateur | Fichier |
| --- | --- |
| Windows | `…-win-amd64-setup.exe` |
| Mac à puce Apple (M1, M2…) | `…-mac-arm64.dmg` |
| Mac Intel | `…-mac-amd64.dmg` |

- **Windows** : lance le `setup.exe`. Si « Windows a protégé votre
  ordinateur » s'affiche : **Informations complémentaires → Exécuter quand
  même** (le jeu n'est pas signé, c'est payant).
- **Mac** : glisse le jeu dans **Applications** et ouvre-le. Bloqué ?
  **Réglages Système → Confidentialité et sécurité → Ouvrir quand même**.

## 3. Premier lancement

Choisis ta ROM européenne (ou glisse-la sur l'icône du jeu). Le jeu la
transforme lui-même en DQ9 Extended v1.0.2 (Internet requis, une seule fois)
et s'en souvient. Une ROM déjà en Extended v1.0.2 marche aussi. Si ta ROM est
refusée, le message dit quoi faire.

## 4. Jouer à plusieurs

Comme sur DS : l'un ouvre son monde au multijoueur, l'autre le rejoint.

- **Même réseau** (à la maison) : rien à régler.
- **À distance** : chez les deux joueurs, **Échap → Général → Netplay →
  En ligne**. Pas d'adresse IP à échanger. Si ça ne se connecte pas :
  **En ligne (relais)**.

Il faut la même version du jeu des deux côtés. En ligne, ton monde ouvert est
visible par tous les joueurs de DQ9 Extended.

## 5. Sauvegardes

Le jeu sauvegarde comme sur DS (à l'église), ici (le dossier garde l'ancien
nom du projet, DQ9Extended) :

- Windows : `Documents\DQ9Extended\saves\DQ9Extended.sav`
- Mac : `~/Library/Application Support/DQ9Extended/saves/DQ9Extended.sav`
  (Finder → **Aller → Aller au dossier…**)

**Reprendre une partie** (émulateur, DQ9Recompiled…) : jeu fermé, copie ton
`.sav` dans `saves` sous le nom `DQ9Extended.sav`. Fais des copies de secours.

## 6. Commandes

| DS | Clavier | Manette |
| --- | --- | --- |
| Croix | Flèches | Croix ou stick gauche |
| A / B | Z / X | Droite / Bas |
| X / Y | S / A | Haut / Gauche |
| L / R (caméra) | Q / W | L / R |
| Start / Select | Entrée / Retour arrière | Start / Select |

Souris : l'écran du bas est tactile, la molette zoome. Alt+Entrée : plein
écran. Tab : avance rapide. Échap : options. F1–F12 : charger un état,
Maj+F1–F12 : le sauver.

## 7. Mises à jour et problèmes

Le jeu propose les mises à jour au démarrage.

Un problème ? Ouvre un
[ticket](https://github.com/Jiplay/Starflight/issues) avec le dernier
fichier de `logs` (Windows : `%LOCALAPPDATA%\Programs\DQ9Extended\logs` ;
Mac : `~/Library/Application Support/DQ9Extended/logs`). Pour le contenu
d'Extended (quête, objet, texte) : [DQ9 Extended](https://github.com/damien080505/DQ9-Extended).

## Crédits

[DQ9 Extended](https://github.com/damien080505/DQ9-Extended) (damien080505,
avec son accord), [DQ9Recompiled](https://github.com/birabittoh/DQ9Recompiled)
(birabittoh), [ndsrecomp](https://github.com/mstan/ndsrecomp),
[melonDS](https://melonds.kuribo64.net/),
[dqix-decomp](https://github.com/dqix/dqix-decomp). Projet de fans, non
officiel, sans lien avec Square Enix ni Nintendo. Il faut posséder la
cartouche.

---

## Playing in English

**Starflight** is DQ9 Extended as a native PC and Mac game.

1. **You need** your own **European** Dragon Quest IX ROM (`.nds`, dumped from
   your cartridge, e.g. with
   [GodMode9i](https://github.com/DS-Homebrew/GodMode9i)) and Windows 10/11
   (64-bit) or macOS 13+. US and Japanese ROMs don't work.
2. **Install** from the
   [latest release](https://github.com/Jiplay/Starflight/releases/latest):
   `win-amd64-setup.exe` (Windows; on "Windows protected your PC": **More
   info → Run anyway**), `mac-arm64.dmg` (Apple-chip Mac) or `mac-amd64.dmg`
   (Intel Mac). On a Mac, drag the app to Applications; if it's blocked:
   **System Settings → Privacy & Security → Open Anyway**.
3. **First launch**: pick your European ROM (or drop it on the icon). The game
   turns it into DQ9 Extended v1.0.2 itself (Internet needed, once).
4. **Multiplayer**: on the same network, nothing to set up. Remote: both
   players set **Esc → General → Netplay → Online** (or **Online (relay)** if
   it won't connect), then one opens the Rapportal and the other joins from
   the Stornway inn. No IP to share; same game version on both sides. While
   your world is open online, every DQ9 Extended player can see it.
5. **Saves**: `Documents\DQ9Extended\saves` (Windows),
   `~/Library/Application Support/DQ9Extended/saves` (Mac). The folder keeps the project's
   old name. Back them up.
6. **Problems**: open an
   [issue](https://github.com/Jiplay/Starflight/issues) with the newest
   file from `logs` (`%LOCALAPPDATA%\Programs\DQ9Extended\logs` on Windows,
   `~/Library/Application Support/DQ9Extended/logs` on Mac).

Fan project, not affiliated with Square Enix or Nintendo. You need to own the
cartridge.
