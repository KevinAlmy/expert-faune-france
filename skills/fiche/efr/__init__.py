"""Expert faune de France : règles, contrats et outils du skill « fiche ».

Organisation (règles pures d'abord, entrées-sorties à la marge) :

- ``erreurs``, ``texte``, ``licences``, ``affirmations``, ``contextes`` : bases sans effet de bord ;
- ``registre``, ``profils`` : configuration validée (refus d'une configuration invalide) ;
- ``admission``, ``preuves``, ``reutilisation``, ``photos_regles``, ``localisation`` : décisions pures ;
- ``publication``, ``controles``, ``journal``, ``validation`` : export public, traces, usages, invariants ;
- ``reseau``, ``fichiers`` : accès réseau sûr et écritures atomiques ;
- ``taxref``, ``photos``, ``html``, ``migration`` : intégrations et rendus ;
- ``cli`` : unique point d'entrée des commandes (les scripts de ``scripts/`` l'appellent).
"""

VERSION = "0.2.0"
FORMAT_FICHE = "0.3"
