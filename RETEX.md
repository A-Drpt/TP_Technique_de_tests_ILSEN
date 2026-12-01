# Retour d'expérience

## Ressenti à chaud et compréhension du sujet

Pour ce projet de triangulation, comprendre le sujet était essentiel. J'ai eu des difficultés avec certains aspects techniques, en particulier la représentation binaire du `PointSet`, le choix d'un algorithme parmi les différentes méthodes de triangulation et la succession d'étapes pour obtenir le traingle.

Bien qu'elle m'ait permis de rélfléchir aux comportements à vérifier et aux tests à implémenter, j'ai aussi eu du mal à avancer dans le flou de la démarche test-first. Le fait que les tests échouent volontairement avant l'implémentation à été difficile à concevoir et à mettre en place. Le README ne demandait pas de visualiseur, et l'absence de dessin / réalisation visuelle m'a parfois donné l'impression d'avancer à l'aveugle. Je me suis même parfois senti bloqué en terminant une étape sans savoir vraiment ce qu'il fallait que je fasse par la suite. Malgré ces difficultés, j'ai trouvé le sujet intéressant : il m'a fait découvrir des notions nouvelles et donné envie d'en apprendre davantage tant sur les tests que sur le sujet en lui même.

## Ce qui a bien fonctionné et ce qui a été plus difficile

Mon plan initial prévoyait de tester plusieurs cas répartis en différentes catégories : peu de points, points alignés ou dupliqués, points intérieurs, erreurs de l'API et performance. Avancer par petites étapes et expliquer chaque résultat m'a ensuite permis de mieux comprendre le rôle des tests et des composants.

Avant l'étape d'implémentation, j'ai passé en revue les tests a révélé une faiblesse importante : certains contrôles vérifiaient une propriété de tous les triangles, mais acceptaient aussi qu'il n'y en ait aucun. Le test de stabilité comparait seulement le nombre de triangles, pas les triangles eux-mêmes. Nous avons renforcé ces assertions. J'aurais pu repérer ces problèmes plus tôt en me demandant, pour chaque test : « Est-ce qu'il échouerait si la fonction renvoyait toujours une liste vide ? »

## Retour sur le plan de tests

Le plan initial était une bonne base, car il décrivait des comportements importants sans imposer un algorithme — ce qui n'était pas demandé dans la consigne. Il était cependant parfois trop général : par exemple, attendre deux triangles pour un carré ne vérifie pas à lui seul que ces triangles couvrent bien le carré. La confrontation à l'implémentation nous a donc conduits à préciser certains tests, comme le README le permet.

Le plan évoquait aussi un parcours complet entre les composants. Les tests de l'API simulent le `PointSetManager` : ils couvrent les réponses de succès, d'absence de données et d'indisponibilité sans dépendre d'un autre serveur. Une vérification avec un `PointSetManager` réellement lancé resterait utile pour valider l'adresse de service et l'interopérabilité des formats.

## Choix de l'algorithme

La consigne ne prescrivait pas d'algorithme. Nous avons retenu Bowyer-Watson, car il travaille à partir d'une liste de points qui n'a pas besoin de décrire le contour d'un polygone. Il peut aussi intégrer des points intérieurs en les insérant progressivement. Son principe était assez direct à implémenter sans bibliothèque géométrique externe. Une version simple a toutefois un coût quadratique dans le pire cas ; les mesures de performance servent à évaluer ce compromis.

## Ce que j'ai compris du format binaire

Un `PointSet` est une liste de points `(x, y)`. Pour l'échanger, on encode d'abord le nombre de points sur 4 octets. Chaque point occupe ensuite 8 octets : 4 pour X et 4 pour Y, chacun encodé comme un nombre flottant de 32 bits. Pour `N` points, la taille est donc `4 + 8 × N` octets.

La réponse `Triangles` contient d'abord exactement cette partie `PointSet`, afin de transmettre les sommets. Elle ajoute ensuite le nombre de triangles sur 4 octets, puis trois indices de sommets par triangle, sur 4 octets chacun.Un indice désigne la position d'un point dans la liste ; il ne contient pas ses coordonnées. Pour `T` triangles, la taille totale est `4 + 8 × N + 4 + 12 × T` octets.

Dans la consigne, `unsigned` signifie que les compteurs et les indices ne sont pas négatifs ; elle précise qu'ils occupent 4 octets. Elle ne précise toutefois pas leur ordre d'octets. L'implémentation a choisi le little-endian. Par exemple, l'entier 258 s'écrit `02 01 00 00` en little-endian et `00 00 01 02` en big-endian. La valeur reste 258 : seul l'ordre des octets change. Ce choix ne modifie donc pas les triangles calculés, mais doit être identique chez les composants qui échangent les données. Il restera à le confirmer avec le `PointSetManager`.

## Vérifications et améliorations possibles

Les tests de performance mesurent la triangulation de 200 et 1 000 points, l'encodage et le décodage du `PointSet`, ainsi que l'encodage des triangles. Sur la machine utilisée pour le développement, une mesure a donné environ 0,095 seconde pour 200 points et 2,3 secondes pour 1 000 points. Ces valeurs sont indicatives et ne constituent pas des seuils de réussite.

Les cibles `test`, `unit_test`, `perf_test`, `coverage`, `lint` et `doc` ont été vérifiées. Les modules de production atteignent 100 % de couverture. Ruff passe, mais signale deux paires de règles de documentation incompatibles ; aucune règle n'a été retirée.

Avec plus de temps, j'ajouterais des tests pour des coordonnées très petites ou très grandes et des configurations proches de la cocircularité. Je mesurerais aussi l'algorithme sur différentes distributions de points et je confirmerais la convention little-endian avec le service gestionnaire avant un déploiement réel.
