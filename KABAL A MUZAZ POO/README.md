🏢 Système de Gestion d'Employés (Employee Management System)
Application de bureau développée en Python dans le cadre de l'examen final du cours de Programmation Orientée Objet (L3 Génie Logiciel) à l'Université Nouveaux Horizons (UNH).

Ce projet implémente une solution logicielle complète pour la gestion du personnel, la génération de bulletins de paie, et la gestion des tâches, tout en respectant rigoureusement les standards de la POO et les Design Patterns.

📋 Table des Matières
Fonctionnalités
Concepts POO & Design Patterns
Prérequis
Installation & Exécution
Configuration
Guide d'Utilisation
✨ Fonctionnalités
Tableau de Bord (Dashboard) : Vue d'ensemble avec statistiques globales (nombre d'employés, masse salariale totale) et journal des notifications en temps réel.
Gestion des Employés : Ajout, visualisation et suppression d'employés. Formulaire dynamique qui s'adapte au type d'employé (Manager, Développeur, Stagiaire).
Gestion de la Paie : Calcul automatique des salaires nets en fonction du rôle (bonus, heures supplémentaires, bourses). Exportation des rapports de paie au format CSV.
Gestion des Tâches : Assignation de tâches aux employés, suivi de leur statut (En attente, En cours, Terminé) et suppression.
Persistance des Données : Sauvegarde et chargement automatiques des données via un fichier JSON local.
🏗 Concepts POO & Design Patterns
Ce projet démontre l'application des concepts exigés par le syllabus du cours :

Encapsulation : Attributs privés (__attribut) avec utilisation de @property pour une validation stricte des données.
Héritage (3 niveaux) : Person (ABC) → Employee → Manager / Developer / Intern. Utilisation de super().
Polymorphisme : Redéfinition de calculate_salary() et get_details() dans les sous-classes. Utilisation du Duck Typing avec la classe Contractor.
Abstraction : Classe abstraite Person avec méthodes abstraites (@abstractmethod).
Design Pattern Singleton : EmployeeDatabase garantit une instance unique de la base de données.
Design Pattern Factory : EmployeeFactory centralise et gère la création des objets employés.
Design Pattern Observer : NotificationSystem reçoit les mises à jour de la base de données en temps réel.
Gestion des Exceptions : Hiérarchie d'exceptions personnalisées (EmployeeError, DuplicateEmployeeError, etc.) avec blocs try/except/finally.
💻 Prérequis
Python 3.8 ou supérieur doit être installé sur votre machine.
Aucune bibliothèque tierce n'est requise. L'application utilise uniquement la bibliothèque standard de Python (tkinter, json, csv, uuid, abc).
🚀 Installation & Exécution
Cloner le dépôtOuvrez votre terminal et exécutez :
git clone https://github.com/votre-nom-utilisateur/employee-management-system.gitcd employee-management-system
Lancer l'application
Exécutez le fichier principal avec Python :
bash

python employee_app.py
(Note : Sur certains systèmes Mac/Linux, utilisez python3 employee_app.py)
Données de démonstration
Au premier lancement, l'application génère automatiquement 20 employés de démonstration pour faciliter les tests.
⚙️ Configuration
L'application ne nécessite pas de fichier de configuration complexe. Cependant, vous pouvez ajuster certains paramètres directement dans le code source (employee_app.py) :

Fichier de base de données : Par défaut, les données sont sauvegardées dans employees_data.json (créé automatiquement dans le même dossier).
Constantes de calcul : Vous pouvez modifier les taux de rémunération dans la section CONSTANTS du code :
python

MANAGER_BONUS_RATE = 0.20      # 20% de bonus
DEVELOPER_OVERTIME_RATE = 50.0 # 50$ de l'heure supplémentaire
INTERN_STIPEND_RATE = 0.60     # 60% du salaire de base
Réinitialisation des données : Pour vider la base de données et régénérer les 20 employés de démonstration, supprimez simplement le fichier employees_data.json et relancez l'application.
📖 Guide d'Utilisation
L'interface est divisée en 4 onglets principaux :

📊 Dashboard
Consultez les statistiques rapides (Total Employés, Paie Mensuelle).
Visualisez les 5 dernières notifications système (ajouts, suppressions, tâches).
👥 Employés
Cliquez sur Ajouter Employé : Un formulaire s'ouvre. Sélectionnez le type d'employé (Manager, Dev, Intern) pour voir les champs spécifiques changer dynamiquement. Remplissez les champs et cliquez sur Sauvegarder.
Sélectionnez une ligne dans le tableau et cliquez sur Voir Détails pour afficher la fiche complète.
Sélectionnez une ligne et cliquez sur Supprimer pour retirer un employé de la base de données.
💰 Paie
Visualisez le rapport de paie pour tous les employés.
Observez la colonne "Bonus/Déduction" qui s'ajuste selon le rôle.
Cliquez sur Exporter en CSV pour télécharger le rapport de paie (compatible Excel).
✅ Gestion des Tâches
Sélectionnez un ID d'employé dans le menu déroulant.
Entrez un titre de tâche et cliquez sur Assigner Tâche.
Sélectionnez une tâche dans le tableau et utilisez les boutons Marquer en cours ou Marquer Terminé pour mettre à jour son statut.