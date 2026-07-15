"""
Système de Gestion d'Employés
=============================
Application de bureau développée en Python (Tkinter) pour l'examen final 
du cours de Programmation Orientée Objet (L3 Génie Logiciel).

Ce module implémente l'architecture complète du système, démontrant 
l'application des 4 piliers de la POO, des Design Patterns (Singleton, 
Factory, Observer), la gestion des exceptions personnalisées, et la 
persistance des données via JSON.

Auteur : [Votre Nom]
Enseignant : Prof. Patrick Mukala
Université : Université Nouveaux Horizons (UNH)
"""

import json
import os
import csv
import uuid
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Dict, Any, Optional

# ============================================================
# PALETTE DE COULEURS UI (Constantes globales en MAJUSCULES)
# ============================================================
PRIMARY_COLOR = "#4F46E5"   # Indigo pour les éléments principaux
DANGER_COLOR = "#EF4444"    # Rouge pour les actions destructives
SUCCESS_COLOR = "#10B981"   # Vert pour les actions de réussite
BG_COLOR = "#F3F4F6"        # Gris clair pour l'arrière-plan
TEXT_DARK = "#1F2937"       # Gris foncé pour le texte
TEXT_LIGHT = "#FFFFFF"      # Blanc pour le texte sur fond coloré

# ============================================================
# CONSTANTES MÉTIER
# ============================================================
DATA_FILE = "employees_data.json"
DEPARTMENTS = ["Engineering", "Sales", "Marketing", "HR", "Finance", "Operations"]
EMPLOYEE_TYPES = ["Manager", "Developer", "Intern"]
MANAGER_BONUS_RATE = 0.20       # Taux de bonus pour les managers (20%)
DEVELOPER_OVERTIME_RATE = 50.0  # Taux horaire pour les heures supplémentaires
INTERN_STIPEND_RATE = 0.60      # Taux de bourse pour les stagiaires (60%)


# ============================================================
# EXCEPTIONS PERSONNALISÉES
# ============================================================
class EmployeeError(Exception):
    """Exception de base pour toutes les erreurs liées aux employés."""
    
    def __init__(self, message: str):
        """Initialise l'exception avec un message personnalisé.
        
        Args:
            message (str): Description de l'erreur.
        """
        self.message = message
        super().__init__(self.message)


class EmployeeNotFoundError(EmployeeError):
    """Levée lorsqu'un employé est introuvable dans la base de données."""
    
    def __init__(self, employee_id: str):
        """Initialise l'exception avec l'ID de l'employé manquant.
        
        Args:
            employee_id (str): L'identifiant de l'employé non trouvé.
        """
        super().__init__("Employee with ID '" + str(employee_id) + "' not found.")


class InvalidEmployeeDataError(EmployeeError):
    """Levée lorsque les données d'un employé échouent à la validation."""
    
    def __init__(self, field: str, reason: str):
        """Initialise l'exception avec le champ invalide et la raison.
        
        Args:
            field (str): Le nom du champ invalide (ex: 'age', 'email').
            reason (str): La raison de l'échec de validation.
        """
        super().__init__("Invalid data for '" + str(field) + "': " + str(reason))


class DuplicateEmployeeError(EmployeeError):
    """Levée lors d'une tentative d'ajout d'un employé avec un ID existant."""
    
    def __init__(self, employee_id: str):
        """Initialise l'exception avec l'ID en double.
        
        Args:
            employee_id (str): L'identifiant qui existe déjà.
        """
        super().__init__("Employee with ID '" + str(employee_id) + "' already exists.")


class TaskError(Exception):
    """Exception de base pour les erreurs liées aux tâches."""
    
    def __init__(self, message: str):
        """Initialise l'exception.
        
        Args:
            message (str): Description de l'erreur.
        """
        self.message = message
        super().__init__(self.message)


# ============================================================
# MODÈLE DE DONNÉES : TÂCHES
# ============================================================
class Task:
    """Représente une tâche assignée à un employé."""
    
    def __init__(self, title: str, status: str = "Pending"):
        """Initialise une nouvelle tâche.
        
        Args:
            title (str): Le titre ou la description de la tâche.
            status (str, optional): Le statut initial. Defaults to "Pending".
        """
        self.task_id = uuid.uuid4().hex[:8]  # Génération d'un ID unique court
        self.title = title
        self.status = status
        self.created_at = datetime.now().strftime("%Y-%m-%d %H:%M")

    def update_status(self, new_status: str):
        """Met à jour le statut de la tâche avec validation.
        
        Args:
            new_status (str): Le nouveau statut ('Pending', 'In Progress', 'Completed').
            
        Raises:
            TaskError: Si le statut fourni n'est pas valide.
        """
        if new_status not in ["Pending", "In Progress", "Completed"]:
            raise TaskError("Invalid status.")
        self.status = new_status

    def to_dict(self) -> Dict[str, str]:
        """Sérialise l'objet Task en dictionnaire pour le stockage JSON.
        
        Returns:
            Dict[str, str]: Représentation dictionnaire de la tâche.
        """
        return {
            "task_id": self.task_id, 
            "title": self.title, 
            "status": self.status, 
            "created_at": self.created_at
        }


# ============================================================
# ABSTRACTION & INHERITANCE (Niveau 1 & 2)
# ============================================================
class Person(ABC):
    """
    Classe Abstraite (ABC) représentant une personne.
    
    Démontre le concept d'ABSTRACTION : Elle définit l'interface commune 
    (get_details, calculate_salary) mais ne peut pas être instanciée directement.
    """
    
    def __init__(self, name: str, age: int, email: str, phone: str):
        """Initialise les attributs de base d'une personne.
        
        L'initialisation délègue la validation aux setters (Encapsulation).
        
        Args:
            name (str): Nom complet.
            age (int): Âge (entre 18 et 100).
            email (str): Adresse email.
            phone (str): Numéro de téléphone.
        """
        self.name = name
        self.age = age
        self.email = email
        self.phone = phone

    # --- ENCAPSULATION : Propriétés avec validation ---
    
    @property
    def name(self) -> str:
        """Getter pour l'attribut privé __name."""
        return self.__name

    @name.setter
    def name(self, value: str):
        """Setter pour __name avec validation."""
        if not isinstance(value, str) or len(value.strip()) < 2:
            raise InvalidEmployeeDataError("name", "must be >= 2 chars")
        self.__name = value.strip()

    @property
    def age(self) -> int:
        """Getter pour l'attribut privé __age."""
        return self.__age

    @age.setter
    def age(self, value: int):
        """Setter pour __age avec validation."""
        if not isinstance(value, int) or value < 18 or value > 100:
            raise InvalidEmployeeDataError("age", "must be 18-100")
        self.__age = value

    @property
    def email(self) -> str:
        """Getter pour l'attribut privé __email."""
        return self.__email

    @email.setter
    def email(self, value: str):
        """Setter pour __email avec validation."""
        if "@" not in value or "." not in value:
            raise InvalidEmployeeDataError("email", "invalid format")
        self.__email = value.strip().lower()

    @property
    def phone(self) -> str:
        """Getter pour l'attribut privé __phone."""
        return self.__phone

    @phone.setter
    def phone(self, value: str):
        """Setter pour __phone avec validation."""
        if len(str(value).strip()) < 7:
            raise InvalidEmployeeDataError("phone", "must be >= 7 chars")
        self.__phone = str(value).strip()

    # --- MÉTHODES ABSTRAITES : Doivent être implémentées par les sous-classes ---
    
    @abstractmethod
    def get_details(self) -> str:
        """Retourne les détails formatés de la personne.
        
        Returns:
            str: Les informations de la personne.
        """
        pass

    @abstractmethod
    def calculate_salary(self) -> float:
        """Calcule et retourne le salaire.
        
        Returns:
            float: Le salaire calculé.
        """
        pass


class Employee(Person):
    """
    Classe de base pour tous les employés (Niveau 2 d'héritage).
    
    Hérite de Person et ajoute des attributs spécifiques au monde du travail.
    """
    
    def __init__(self, name: str, age: int, email: str, phone: str, 
                 employee_id: str, department: str, base_salary: float, 
                 hire_date: Optional[str] = None):
        """Initialise un employé.
        
        Args:
            name (str): Hérité de Person.
            age (int): Hérité de Person.
            email (str): Hérité de Person.
            phone (str): Hérité de Person.
            employee_id (str): Identifiant unique de l'employé.
            department (str): Département de l'employé.
            base_salary (float): Salaire de base mensuel.
            hire_date (Optional[str], optional): Date d'embauche. Defaults to today.
        """
        # Utilisation de super() pour appeler le constructeur parent
        super().__init__(name, age, email, phone)
        self.employee_id = employee_id
        self.department = department
        self.base_salary = base_salary
        self.hire_date = hire_date if hire_date else datetime.now().strftime("%Y-%m-%d")
        self.tasks: List[Task] = []  # Liste des tâches assignées

    @property
    def employee_id(self) -> str:
        """Getter pour __employee_id."""
        return self.__employee_id

    @employee_id.setter
    def employee_id(self, value: str):
        """Setter pour __employee_id."""
        if len(str(value).strip()) < 3:
            raise InvalidEmployeeDataError("ID", "must be >= 3 chars")
        self.__employee_id = str(value).strip().upper()

    @property
    def department(self) -> str:
        """Getter pour __department."""
        return self.__department

    @department.setter
    def department(self, value: str):
        """Setter pour __department."""
        if value not in DEPARTMENTS:
            raise InvalidEmployeeDataError("dept", "invalid")
        self.__department = value

    @property
    def base_salary(self) -> float:
        """Getter pour __base_salary."""
        return self.__base_salary

    @base_salary.setter
    def base_salary(self, value: float):
        """Setter pour __base_salary."""
        if float(value) <= 0:
            raise InvalidEmployeeDataError("salary", "must be > 0")
        self.__base_salary = float(value)

    def add_task(self, task: Task):
        """Ajoute une tâche à la liste de l'employé.
        
        Args:
            task (Task): L'objet Task à ajouter.
        """
        self.tasks.append(task)

    def get_details(self) -> str:
        """Retourne les détails de l'employé. Implémente la méthode abstraite."""
        details = "ID: {}\nName: {}\nAge: {}\nEmail: {}\nDept: {}\nBase: ${:.2f}\nHired: {}\n".format(
            self.employee_id, self.name, self.age, self.email, self.department, self.base_salary, self.hire_date
        )
        return details

    def calculate_salary(self) -> float:
        """Calcule le salaire de base. Sera surchargé par les sous-classes (Polymorphisme)."""
        return self.base_salary

    def to_dict(self) -> Dict[str, Any]:
        """Sérialise l'employé en dictionnaire pour JSON.
        
        Returns:
            Dict[str, Any]: Dictionnaire contenant tous les attributs.
        """
        return {
            "type": self.__class__.__name__, "name": self.name, "age": self.age, "email": self.email,
            "phone": self.phone, "employee_id": self.employee_id, "department": self.department,
            "base_salary": self.base_salary, "hire_date": self.hire_date,
            "tasks": [t.to_dict() for t in self.tasks]
        }


# ============================================================
# INHERITANCE (Niveau 3) & POLYMORPHISM
# ============================================================
class Manager(Employee):
    """
    Sous-classe Manager (Niveau 3 d'héritage).
    Démontre la SURCHARGE de méthodes (Method Overriding).
    """
    
    def __init__(self, name: str, age: int, email: str, phone: str, 
                 employee_id: str, department: str, base_salary: float, 
                 team_size: int = 0, hire_date: Optional[str] = None):
        """Initialise un Manager."""
        super().__init__(name, age, email, phone, employee_id, department, base_salary, hire_date)
        self.team_size = team_size

    @property
    def team_size(self) -> int:
        """Getter pour __team_size."""
        return self.__team_size

    @team_size.setter
    def team_size(self, value: int):
        """Setter pour __team_size."""
        if int(value) < 0:
            raise InvalidEmployeeDataError("team", "must be >= 0")
        self.__team_size = int(value)

    def calculate_salary(self) -> float:
        """Surcharge de calculate_salary. 
        Salaire = Base + (Base * 20%) + (Taille équipe * 100$)."""
        return self.base_salary + (self.base_salary * MANAGER_BONUS_RATE) + (self.team_size * 100)

    def get_details(self) -> str:
        """Surcharge de get_details. Étend la méthode parente avec super()."""
        base = super().get_details()
        return base + "Role: Manager\nTeam Size: {}\nTotal Salary: ${:.2f}\n".format(self.team_size, self.calculate_salary())

    def to_dict(self) -> Dict[str, Any]:
        """Étend la sérialisation de base."""
        data = super().to_dict()
        data["team_size"] = self.team_size
        return data


class Developer(Employee):
    """Sous-classe Developer (Niveau 3 d'héritage)."""
    
    def __init__(self, name: str, age: int, email: str, phone: str, 
                 employee_id: str, department: str, base_salary: float, 
                 programming_languages: Optional[List[str]] = None, 
                 overtime_hours: float = 0.0, hire_date: Optional[str] = None):
        """Initialise un Developer."""
        super().__init__(name, age, email, phone, employee_id, department, base_salary, hire_date)
        self.programming_languages = programming_languages if programming_languages else []
        self.overtime_hours = overtime_hours

    @property
    def programming_languages(self) -> List[str]:
        """Getter pour __programming_languages."""
        return self.__programming_languages

    @programming_languages.setter
    def programming_languages(self, value: List[str]):
        """Setter pour __programming_languages."""
        if not isinstance(value, list):
            raise InvalidEmployeeDataError("langs", "must be list")
        self.__programming_languages = value

    @property
    def overtime_hours(self) -> float:
        """Getter pour __overtime_hours."""
        return self.__overtime_hours

    @overtime_hours.setter
    def overtime_hours(self, value: float):
        """Setter pour __overtime_hours."""
        if float(value) < 0:
            raise InvalidEmployeeDataError("overtime", "must be >= 0")
        self.__overtime_hours = float(value)

    def calculate_salary(self) -> float:
        """Surcharge de calculate_salary.
        Salaire = Base + (Heures supp * 50$)."""
        return self.base_salary + (self.overtime_hours * DEVELOPER_OVERTIME_RATE)

    def get_details(self) -> str:
        """Surcharge de get_details."""
        base = super().get_details()
        langs = ", ".join(self.programming_languages)
        return base + "Role: Developer\nLanguages: {}\nTotal Salary: ${:.2f}\n".format(langs, self.calculate_salary())

    def to_dict(self) -> Dict[str, Any]:
        """Étend la sérialisation de base."""
        data = super().to_dict()
        data["programming_languages"] = self.programming_languages
        data["overtime_hours"] = self.overtime_hours
        return data


class Intern(Employee):
    """Sous-classe Intern (Niveau 3 d'héritage)."""
    
    def __init__(self, name: str, age: int, email: str, phone: str, 
                 employee_id: str, department: str, base_salary: float, 
                 school: str = "Unknown", duration_months: int = 3, 
                 hire_date: Optional[str] = None):
        """Initialise un Intern."""
        super().__init__(name, age, email, phone, employee_id, department, base_salary, hire_date)
        self.school = school
        self.duration_months = duration_months

    @property
    def school(self) -> str:
        """Getter pour __school."""
        return self.__school

    @school.setter
    def school(self, value: str):
        """Setter pour __school."""
        if len(str(value)) < 2:
            raise InvalidEmployeeDataError("school", "too short")
        self.__school = str(value)

    @property
    def duration_months(self) -> int:
        """Getter pour __duration_months."""
        return self.__duration_months

    @duration_months.setter
    def duration_months(self, value: int):
        """Setter pour __duration_months."""
        if not 1 <= int(value) <= 12:
            raise InvalidEmployeeDataError("duration", "1-12 months")
        self.__duration_months = int(value)

    def calculate_salary(self) -> float:
        """Surcharge de calculate_salary.
        Bourse = Base * 60%."""
        return self.base_salary * INTERN_STIPEND_RATE

    def get_details(self) -> str:
        """Surcharge de get_details."""
        base = super().get_details()
        return base + "Role: Intern\nSchool: {}\nTotal Stipend: ${:.2f}\n".format(self.school, self.calculate_salary())

    def to_dict(self) -> Dict[str, Any]:
        """Étend la sérialisation de base."""
        data = super().to_dict()
        data["school"] = self.school
        data["duration_months"] = self.duration_months
        return data


class Contractor:
    """
    Classe démontrant le DUCK TYPING (Polymorphisme).
    
    N'hérite PAS de Employee ou Person, mais possède les mêmes méthodes 
    (calculate_salary, get_details). Peut donc être utilisée polymorphiquement 
    avec les autres employés.
    """
    
    def __init__(self, cid: str, name: str, rate: float, hours: float):
        """Initialise un Contractor.
        
        Args:
            cid (str): Identifiant du contractuel.
            name (str): Nom.
            rate (float): Taux horaire.
            hours (float): Heures travaillées.
        """
        self.contractor_id = cid
        self.name = name
        self.hourly_rate = rate
        self.hours_worked = hours

    def calculate_salary(self) -> float:
        """Calcule le paiement du contracteur (Duck typing)."""
        return self.hourly_rate * self.hours_worked


# ============================================================
# DESIGN PATTERNS : OBSERVER, SINGLETON, FACTORY
# ============================================================
class Observer(ABC):
    """Interface abstraite pour le pattern Observer."""
    
    @abstractmethod
    def update(self, event_type: str, data: Any):
        """Méthode appelée lorsque le sujet notifie d'un changement.
        
        Args:
            event_type (str): Type d'événement ('add', 'remove', etc.).
            data (Any): Données associées à l'événement.
        """
        pass


class NotificationSystem(Observer):
    """Observateur concret qui journalise les notifications système."""
    
    def __init__(self):
        """Initialise le système avec une liste vide de notifications."""
        self.notifications: List[str] = []

    def update(self, event_type: str, data: Any):
        """Implémente la mise à jour. Ajoute un message horodaté à la liste."""
        msg = "[{}] {}: {}".format(datetime.now().strftime('%H:%M:%S'), event_type.upper(), data)
        self.notifications.append(msg)


class EmployeeDatabase:
    """
    Base de données gérant les employés.
    
    Implémente le pattern SINGLETON : garantit qu'une seule instance de base 
    de données existe pendant l'exécution (évite les conflits d'écriture de fichier).
    Agit également comme le SUJET dans le pattern Observer.
    """
    
    _instance = None  # Attribut de classe pour stocker l'instance unique
    
    def __new__(cls, *args, **kwargs):
        """Redéfinition de __new__ pour créer l'instance une seule fois (Singleton)."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self, file_path: str = DATA_FILE):
        """Initialise la base de données. Ne s'exécute qu'une fois.
        
        Args:
            file_path (str, optional): Chemin du fichier JSON. Defaults to DATA_FILE.
        """
        if self._initialized:
            return
        self._initialized = True
        self.__file_path = file_path
        self.__employees: Dict[str, Employee] = {}
        self.__observers: List[Observer] = []
        self.load_from_file()

    def add_observer(self, obs: Observer):
        """Ajoute un observateur à la liste (Pattern Observer)."""
        self.__observers.append(obs)

    def _notify(self, event: str, data: Any):
        """Notifie tous les observateurs enregistrés d'un changement."""
        for obs in self.__observers:
            obs.update(event, data)

    def add_employee(self, emp: Employee):
        """Ajoute un employé à la base de données et sauvegarde.
        
        Args:
            emp (Employee): L'objet employé à ajouter.
            
        Raises:
            DuplicateEmployeeError: Si l'ID existe déjà.
        """
        if emp.employee_id in self.__employees:
            raise DuplicateEmployeeError(emp.employee_id)
        self.__employees[emp.employee_id] = emp
        self.save_to_file()
        self._notify("add", str(emp))

    def remove_employee(self, eid: str):
        """Supprime un employé par son ID.
        
        Args:
            eid (str): ID de l'employé.
            
        Raises:
            EmployeeNotFoundError: Si l'ID n'existe pas.
        """
        if eid.upper() not in self.__employees:
            raise EmployeeNotFoundError(eid)
        emp = self.__employees.pop(eid.upper())
        self.save_to_file()
        self._notify("remove", str(emp))

    def get_employee(self, eid: str) -> Employee:
        """Récupère un employé par son ID.
        
        Args:
            eid (str): ID de l'employé.
            
        Returns:
            Employee: L'objet employé trouvé.
            
        Raises:
            EmployeeNotFoundError: Si l'ID n'existe pas.
        """
        if eid.upper() not in self.__employees:
            raise EmployeeNotFoundError(eid)
        return self.__employees[eid.upper()]

    def get_all_employees(self) -> List[Employee]:
        """Retourne une liste de tous les employés."""
        return list(self.__employees.values())

    def save_to_file(self):
        """Sauvegarde les données dans le fichier JSON.
        
        Démontre l'utilisation robuste de try/except pour la persistance.
        """
        try:
            with open(self.__file_path, "w") as f:
                # Utilisation d'une compréhension de dictionnaire pour sérialiser
                json.dump({eid: e.to_dict() for eid, e in self.__employees.items()}, f, indent=2)
        except Exception as e:
            print("Save error: " + str(e))

    def load_from_file(self):
        """Charge les données depuis le fichier JSON s'il existe."""
        if not os.path.exists(self.__file_path):
            return
        try:
            with open(self.__file_path, "r") as f:
                data = json.load(f)
                for eid, edata in data.items():
                    # Utilisation de la Factory pour recréer les objets typés
                    emp = EmployeeFactory.create_from_dict(edata)
                    if emp:
                        self.__employees[emp.employee_id] = emp
        except Exception as e:
            print("Load error: " + str(e))


class EmployeeFactory:
    """
    Implémente le pattern FACTORY.
    
    Centralise la création des objets employés. Le code appelant n'a pas 
    besoin de connaître les classes concrètes, il demande juste un type.
    """
    
    @classmethod
    def create_employee(cls, emp_type: str, **kwargs) -> Employee:
        """Crée et retourne une instance d'employé selon le type demandé.
        
        Args:
            emp_type (str): Le type d'employé ('Manager', 'Developer', 'Intern').
            **kwargs: Les arguments du constructeur correspondant.
            
        Returns:
            Employee: L'instance de l'employé créé.
            
        Raises:
            InvalidEmployeeDataError: Si le type est inconnu.
        """
        classes = {"Manager": Manager, "Developer": Developer, "Intern": Intern}
        if emp_type not in classes:
            raise InvalidEmployeeDataError("type", "invalid")
        return classes[emp_type](**kwargs)

    @classmethod
    def create_from_dict(cls, data: Dict[str, Any]) -> Optional[Employee]:
        """Reconstruit un objet employé depuis un dictionnaire (Désérialisation).
        
        Args:
            data (Dict[str, Any]): Le dictionnaire contenant les données.
            
        Returns:
            Optional[Employee]: L'objet employé reconstruit, ou None si erreur.
        """
        try:
            tasks = data.pop("tasks", [])
            # On retire la clé 'type' pour la passer à create_employee, 
            # et on passe le reste au constructeur via **kwargs
            emp = cls.create_employee(data["type"], **{k: v for k, v in data.items() if k != "type"})
            for t in tasks:
                task = Task(t["title"], t["status"])
                task.task_id = t["task_id"]
                task.created_at = t["created_at"]
                emp.add_task(task)
            return emp
        except Exception as e:
            return None


# ============================================================
# INTERFACE GRAPHIQUE : TKINTER (IHM)
# ============================================================
class EmployeeApp:
    """Contrôleur principal de l'interface graphique Tkinter."""
    
    def __init__(self, root: tk.Tk):
        """Initialise la fenêtre principale et les styles.
        
        Args:
            root (tk.Tk): La fenêtre racine Tkinter.
        """
        self.root = root
        self.root.title("Employee Management System")
        self.root.geometry("950x650")
        self.root.configure(bg=BG_COLOR)
        
        # Instanciation de la base de données (Singleton) et de l'Observer
        self.db = EmployeeDatabase()
        self.notifier = NotificationSystem()
        self.db.add_observer(self.notifier)
        
        self.setup_styles()
        self.setup_ui()

    def setup_styles(self):
        """Configure les styles ttk pour une UI moderne et plate."""
        style = ttk.Style()
        style.theme_use('clam')  # Thème de base plat
        # Configuration des couleurs, polices et padding pour les widgets
        style.configure('.', background=BG_COLOR, foreground=TEXT_DARK, font=('Segoe UI', 10))
        style.configure('TNotebook', background=BG_COLOR, borderwidth=0)
        style.configure('TNotebook.Tab', background=BG_COLOR, foreground=TEXT_DARK, padding=[15, 5], font=('Segoe UI', 10, 'bold'))
        style.map('TNotebook.Tab', background=[('selected', PRIMARY_COLOR)], foreground=[('selected', TEXT_LIGHT)])
        style.configure('Treeview', background=TEXT_LIGHT, foreground=TEXT_DARK, rowheight=30, fieldbackground=TEXT_LIGHT, font=('Segoe UI', 10))
        style.configure('Treeview.Heading', background=PRIMARY_COLOR, foreground=TEXT_LIGHT, font=('Segoe UI', 10, 'bold'))
        style.map('Treeview', background=[('selected', '#E0E7FF')])
        style.configure('Primary.TButton', background=PRIMARY_COLOR, foreground=TEXT_LIGHT, font=('Segoe UI', 10, 'bold'), padding=5)
        style.map('Primary.TButton', background=[('active', '#4338CA')])
        style.configure('Danger.TButton', background=DANGER_COLOR, foreground=TEXT_LIGHT, font=('Segoe UI', 10, 'bold'), padding=5)
        style.map('Danger.TButton', background=[('active', '#DC2626')])
        style.configure('Success.TButton', background=SUCCESS_COLOR, foreground=TEXT_LIGHT, font=('Segoe UI', 10, 'bold'), padding=5)
        style.map('Success.TButton', background=[('active', '#059669')])

    def setup_ui(self):
        """Crée la structure principale de l'interface (Onglets)."""
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(expand=True, fill='both', padx=10, pady=10)
        
        # Initialisation des 4 vues distinctes
        self.tab_dashboard = ttk.Frame(self.notebook)
        self.tab_list = ttk.Frame(self.notebook)
        self.tab_payroll = ttk.Frame(self.notebook)
        self.tab_tasks = ttk.Frame(self.notebook)
        
        self.notebook.add(self.tab_dashboard, text="Dashboard")
        self.notebook.add(self.tab_list, text="Employees")
        self.notebook.add(self.tab_payroll, text="Payroll")
        self.notebook.add(self.tab_tasks, text="Task Management")
        
        self.setup_dashboard()
        self.setup_list()
        self.setup_payroll()
        self.setup_tasks()

    def setup_dashboard(self):
        """Construit la vue du Tableau de Bord (Vue 1)."""
        for w in self.tab_dashboard.winfo_children():
            w.destroy()
            
        ttk.Label(self.tab_dashboard, text="System Overview", font=('Segoe UI', 18, 'bold'), background=BG_COLOR).pack(anchor='w', padx=20, pady=10)
        
        stats_frame = tk.Frame(self.tab_dashboard, bg=BG_COLOR)
        stats_frame.pack(fill='x', padx=20, pady=10)
        
        total_emp = len(self.db.get_all_employees())
        total_pay = sum(e.calculate_salary() for e in self.db.get_all_employees())
        pay_str = "${:.2f}".format(total_pay)
        
        # Création des cartes de statistiques
        cards = [
            ("Total Employees", str(total_emp), PRIMARY_COLOR), 
            ("Monthly Payroll", pay_str, SUCCESS_COLOR)
        ]
        
        for i, (title, val, color) in enumerate(cards):
            card = tk.Frame(stats_frame, bg=color, padx=20, pady=20, width=200, height=100)
            card.grid(row=0, column=i, padx=10)
            card.pack_propagate(False)
            tk.Label(card, text=title, bg=color, fg=TEXT_LIGHT, font=('Segoe UI', 10)).pack(anchor='w')
            tk.Label(card, text=val, bg=color, fg=TEXT_LIGHT, font=('Segoe UI', 20, 'bold')).pack(anchor='w', pady=5)
            
        notif_frame = tk.Frame(self.tab_dashboard, bg=TEXT_LIGHT, padx=15, pady=15)
        notif_frame.pack(fill='both', expand=True, padx=20, pady=20)
        tk.Label(notif_frame, text="Recent Notifications", bg=TEXT_LIGHT, fg=TEXT_DARK, font=('Segoe UI', 12, 'bold')).pack(anchor='w', pady=5)
        
        if self.notifier.notifications:
            for n in self.notifier.notifications[-5:][::-1]:
                tk.Label(notif_frame, text=n, bg=TEXT_LIGHT, fg="#6B7280", font=('Segoe UI', 9)).pack(anchor='w')
        else:
            tk.Label(notif_frame, text="No recent activity.", bg=TEXT_LIGHT, fg="#6B7280").pack(anchor='w')

    def setup_list(self):
        """Construit la vue de Liste des Employés (Vue 2)."""
        for w in self.tab_list.winfo_children():
            w.destroy()
            
        ttk.Label(self.tab_list, text="Manage Employees", font=('Segoe UI', 18, 'bold')).pack(anchor='w', padx=20, pady=10)
        
        btn_frame = tk.Frame(self.tab_list, bg=BG_COLOR)
        btn_frame.pack(fill='x', padx=20, pady=5)
        ttk.Button(btn_frame, text="Add Employee", style='Primary.TButton', command=self.show_add_window).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Delete", style='Danger.TButton', command=self.delete_employee).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="View Details", style='Primary.TButton', command=self.view_details).pack(side='left', padx=5)
        
        cols = ("ID", "Name", "Type", "Department", "Salary")
        self.tree = ttk.Treeview(self.tab_list, columns=cols, show="headings")
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=150, anchor='center')
            
        self.tree.pack(expand=True, fill='both', padx=20, pady=10)
        
        for emp in self.db.get_all_employees():
            salary_str = "${:.2f}".format(emp.calculate_salary())
            self.tree.insert("", 'end', values=(emp.employee_id, emp.name, emp.__class__.__name__, emp.department, salary_str))

    def view_details(self):
        """Gère le clic sur 'View Details' et affiche une boîte de dialogue."""
        selected = self.tree.selection()
        if not selected:
            return
        emp_id = self.tree.item(selected[0])['values'][0]
        try:
            emp = self.db.get_employee(emp_id)
            msg = emp.get_details() + "\nTasks Assigned: " + str(len(emp.tasks))
            messagebox.showinfo("Employee Details", msg)
        except EmployeeError as e:
            messagebox.showerror("Error", e.message)

    def delete_employee(self):
        """Gère la suppression d'un employé avec confirmation."""
        selected = self.tree.selection()
        if not selected:
            return
        emp_id = self.tree.item(selected[0])['values'][0]
        if messagebox.askyesno("Confirm", "Delete employee " + str(emp_id) + "?"):
            try:
                self.db.remove_employee(emp_id)
                self.refresh_all()
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def show_add_window(self):
        """Ouvre une fenêtre secondaire (Toplevel) pour ajouter un employé."""
        win = tk.Toplevel(self.root)
        win.title("Add Employee")
        win.geometry("400x500")
        win.configure(bg=BG_COLOR)
        win.grab_set()  # Rend la fenêtre modale
        
        entries = {}
        fields = [("Name", "name"), ("Age", "age"), ("Email", "email"), ("Phone", "phone"), ("ID", "employee_id"), ("Base Salary", "base_salary")]
        
        for i, (label, key) in enumerate(fields):
            ttk.Label(win, text=label).grid(row=i, column=0, sticky='e', pady=5, padx=5)
            e = ttk.Entry(win, width=25)
            e.grid(row=i, column=1, pady=5, padx=5)
            entries[key] = e
            
        ttk.Label(win, text="Department").grid(row=6, column=0, sticky='e', pady=5)
        dept_cb = ttk.Combobox(win, values=DEPARTMENTS, width=22)
        dept_cb.grid(row=6, column=1, pady=5)
        dept_cb.set(DEPARTMENTS[0])
        
        ttk.Label(win, text="Type").grid(row=7, column=0, sticky='e', pady=5)
        type_cb = ttk.Combobox(win, values=EMPLOYEE_TYPES, width=22)
        type_cb.grid(row=7, column=1, pady=5)
        type_cb.set(EMPLOYEE_TYPES[0])
        
        dynamic_frame = tk.Frame(win, bg=BG_COLOR)
        dynamic_frame.grid(row=8, column=0, columnspan=2, pady=5)
        dynamic_entries = {}

        def toggle(*args):
            """Fonction interne pour changer les champs dynamiquement selon le type."""
            for w in dynamic_frame.winfo_children():
                w.destroy()
            dynamic_entries.clear()
            typ = type_cb.get()
            if typ == "Manager":
                ttk.Label(dynamic_frame, text="Team Size").pack(side='left')
                e = ttk.Entry(dynamic_frame, width=15)
                e.pack(side='left', padx=5)
                dynamic_entries['team_size'] = e
            elif typ == "Developer":
                ttk.Label(dynamic_frame, text="Languages").pack(side='left')
                e = ttk.Entry(dynamic_frame, width=15)
                e.pack(side='left', padx=5)
                dynamic_entries['programming_languages'] = e
            elif typ == "Intern":
                ttk.Label(dynamic_frame, text="School").pack(side='left')
                e = ttk.Entry(dynamic_frame, width=15)
                e.pack(side='left', padx=5)
                dynamic_entries['school'] = e

        type_cb.bind("<<ComboboxSelected>>", toggle)
        toggle()

        def save():
            """Fonction interne pour récupérer les données, instancier via Factory et sauvegarder."""
            try:
                kwargs = {k: e.get() for k, e in entries.items()}
                kwargs["age"] = int(kwargs["age"])
                kwargs["base_salary"] = float(kwargs["base_salary"])
                kwargs["department"] = dept_cb.get()
                typ = type_cb.get()
                
                if typ == "Manager":
                    kwargs["team_size"] = int(dynamic_entries['team_size'].get())
                elif typ == "Developer":
                    langs = dynamic_entries['programming_languages'].get().split(',')
                    kwargs["programming_languages"] = [l.strip() for l in langs]
                    kwargs["overtime_hours"] = 0.0
                elif typ == "Intern":
                    kwargs["school"] = dynamic_entries['school'].get()
                    
                emp = EmployeeFactory.create_employee(typ, **kwargs)
                self.db.add_employee(emp)
                messagebox.showinfo("Success", "Employee Added!")
                win.destroy()
                self.refresh_all()
            except Exception as e:
                messagebox.showerror("Input Error", str(e))

        ttk.Button(win, text="Save", style='Primary.TButton', command=save).grid(row=9, column=0, columnspan=2, pady=20)

    def setup_payroll(self):
        """Construit la vue de Gestion de la Paie (Vue 3)."""
        for w in self.tab_payroll.winfo_children():
            w.destroy()
            
        ttk.Label(self.tab_payroll, text="Monthly Payroll Report", font=('Segoe UI', 18, 'bold')).pack(anchor='w', padx=20, pady=10)
        
        btn_frame = tk.Frame(self.tab_payroll, bg=BG_COLOR)
        btn_frame.pack(fill='x', padx=20, pady=5)
        ttk.Button(btn_frame, text="Export to CSV", style='Success.TButton', command=self.export_payroll).pack(side='left')
        
        cols = ("ID", "Name", "Type", "Base Salary", "Bonus/Deduction", "Net Pay")
        self.payroll_tree = ttk.Treeview(self.tab_payroll, columns=cols, show="headings")
        for c in cols:
            self.payroll_tree.heading(c, text=c)
            self.payroll_tree.column(c, width=120, anchor='center')
            
        self.payroll_tree.pack(expand=True, fill='both', padx=20, pady=10)
        
        total_pay = 0.0
        for emp in self.db.get_all_employees():
            base = emp.base_salary
            net = emp.calculate_salary()
            adj = net - base
            total_pay += net
            base_str = "${:.2f}".format(base)
            adj_str = "${:.2f}".format(adj)
            net_str = "${:.2f}".format(net)
            self.payroll_tree.insert("", 'end', values=(emp.employee_id, emp.name, emp.__class__.__name__, base_str, adj_str, net_str))
            
        total_str = "Total Net Payroll: ${:.2f}".format(total_pay)
        ttk.Label(self.tab_payroll, text=total_str, font=('Segoe UI', 14, 'bold'), foreground=PRIMARY_COLOR).pack(anchor='e', padx=20, pady=10)

    def export_payroll(self):
        """Gère l'exportation du rapport de paie en CSV."""
        file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if not file_path:
            return
        try:
            with open(file_path, mode='w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(["ID", "Name", "Type", "Base", "Adjustment", "Net"])
                for emp in self.db.get_all_employees():
                    base = emp.base_salary
                    net = emp.calculate_salary()
                    writer.writerow([emp.employee_id, emp.name, emp.__class__.__name__, base, net-base, net])
            messagebox.showinfo("Success", "Payroll exported successfully!")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def setup_tasks(self):
        """Construit la vue de Gestion des Tâches (Vue 4)."""
        for w in self.tab_tasks.winfo_children():
            w.destroy()
            
        ttk.Label(self.tab_tasks, text="Task Management", font=('Segoe UI', 18, 'bold')).pack(anchor='w', padx=20, pady=10)
        
        form_frame = tk.Frame(self.tab_tasks, bg=BG_COLOR)
        form_frame.pack(fill='x', padx=20, pady=10)
        
        ttk.Label(form_frame, text="Assign to:", background=BG_COLOR).grid(row=0, column=0, padx=5)
        emp_ids = [e.employee_id for e in self.db.get_all_employees()]
        self.task_emp_cb = ttk.Combobox(form_frame, values=emp_ids, width=15)
        self.task_emp_cb.grid(row=0, column=1, padx=5)
        
        ttk.Label(form_frame, text="Task Title:", background=BG_COLOR).grid(row=0, column=2, padx=5)
        self.task_title_entry = ttk.Entry(form_frame, width=30)
        self.task_title_entry.grid(row=0, column=3, padx=5)
        
        ttk.Button(form_frame, text="Assign Task", style='Primary.TButton', command=self.add_task).grid(row=0, column=4, padx=10)
        
        cols = ("Task ID", "Employee ID", "Title", "Status", "Created At")
        self.task_tree = ttk.Treeview(self.tab_tasks, columns=cols, show="headings")
        for c in cols:
            self.task_tree.heading(c, text=c)
            self.task_tree.column(c, width=140, anchor='center')
            
        self.task_tree.pack(expand=True, fill='both', padx=20, pady=10)
        
        action_frame = tk.Frame(self.tab_tasks, bg=BG_COLOR)
        action_frame.pack(pady=10)
        ttk.Button(action_frame, text="Mark In Progress", style='Primary.TButton', command=lambda: self.update_task("In Progress")).pack(side='left', padx=5)
        ttk.Button(action_frame, text="Mark Completed", style='Success.TButton', command=lambda: self.update_task("Completed")).pack(side='left', padx=5)
        ttk.Button(action_frame, text="Delete Task", style='Danger.TButton', command=self.delete_task).pack(side='left', padx=5)
        
        self.refresh_tasks()

    def add_task(self):
        """Assigne une nouvelle tâche à un employé."""
        emp_id = self.task_emp_cb.get()
        title = self.task_title_entry.get().strip()
        if not emp_id or not title:
            messagebox.showwarning("Warning", "Please select an employee and enter a title.")
            return
        try:
            emp = self.db.get_employee(emp_id)
            emp.add_task(Task(title))
            self.db.save_to_file()
            self.notifier.update("task", "Task '" + title + "' assigned to " + emp.name)
            self.refresh_tasks()
            self.task_title_entry.delete(0, tk.END)
        except EmployeeError as e:
            messagebox.showerror("Error", e.message)

    def update_task(self, new_status: str):
        """Met à jour le statut d'une tâche sélectionnée.
        
        Args:
            new_status (str): Le nouveau statut à appliquer.
        """
        selected = self.task_tree.selection()
        if not selected:
            return
        task_id = self.task_tree.item(selected[0])['values'][0]
        emp_id = self.task_tree.item(selected[0])['values'][1]
        try:
            emp = self.db.get_employee(emp_id)
            for task in emp.tasks:
                if task.task_id == task_id:
                    task.update_status(new_status)
                    self.db.save_to_file()
                    self.refresh_tasks()
                    return
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def delete_task(self):
        """Supprime une tâche assignée."""
        selected = self.task_tree.selection()
        if not selected:
            return
        task_id = self.task_tree.item(selected[0])['values'][0]
        emp_id = self.task_tree.item(selected[0])['values'][1]
        try:
            emp = self.db.get_employee(emp_id)
            emp.tasks = [t for t in emp.tasks if t.task_id != task_id]
            self.db.save_to_file()
            self.refresh_tasks()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def refresh_tasks(self):
        """Rafraîchit le tableau des tâches dans l'UI."""
        for item in self.task_tree.get_children():
            self.task_tree.delete(item)
        for emp in self.db.get_all_employees():
            for task in emp.tasks:
                self.task_tree.insert("", 'end', values=(task.task_id, emp.employee_id, task.title, task.status, task.created_at))

    def refresh_all(self):
        """Rafraîchit toutes les vues de l'application après un changement de données."""
        self.setup_dashboard()
        self.setup_list()
        self.setup_payroll()
        self.setup_tasks()


# ============================================================
# POINT D'ENTRÉE DE L'APPLICATION
# ============================================================
def initialize_dummy_data():
    """Génère 20 employés de démonstration si la base de données est vide."""
    db = EmployeeDatabase()
    if db.get_all_employees():
        return

    print("Loading 20 dummy employees for demo...")
    dummy_data = [
        {"type": "Manager", "name": "Alice Johnson", "age": 42, "email": "alice.j@comp.com", "phone": "1002003001", "employee_id": "EMP001", "department": "Engineering", "base_salary": 8000, "team_size": 12},
        {"type": "Developer", "name": "Bob Smith", "age": 30, "email": "bob.s@comp.com", "phone": "1002003002", "employee_id": "EMP002", "department": "Engineering", "base_salary": 6000, "programming_languages": ["Python", "Java"], "overtime_hours": 20},
        {"type": "Developer", "name": "Charlie Brown", "age": 28, "email": "charlie.b@comp.com", "phone": "1002003003", "employee_id": "EMP003", "department": "Engineering", "base_salary": 5500, "programming_languages": ["JavaScript", "React"], "overtime_hours": 10},
        {"type": "Manager", "name": "Diana Prince", "age": 38, "email": "diana.p@comp.com", "phone": "1002003004", "employee_id": "EMP004", "department": "Sales", "base_salary": 7500, "team_size": 8},
        {"type": "Intern", "name": "Evan Wright", "age": 22, "email": "evan.w@comp.com", "phone": "1002003005", "employee_id": "EMP005", "department": "Marketing", "base_salary": 3000, "school": "UNH", "duration_months": 6},
        {"type": "Intern", "name": "Fiona Green", "age": 21, "email": "fiona.g@comp.com", "phone": "1002003006", "employee_id": "EMP006", "department": "Engineering", "base_salary": 3500, "school": "MIT", "duration_months": 3},
        {"type": "Manager", "name": "George Lucas", "age": 45, "email": "george.l@comp.com", "phone": "1002003007", "employee_id": "EMP007", "department": "Finance", "base_salary": 9000, "team_size": 5},
        {"type": "Developer", "name": "Hermione Granger", "age": 26, "email": "hermione.g@comp.com", "phone": "1002003008", "employee_id": "EMP008", "department": "Finance", "base_salary": 6500, "programming_languages": ["Python", "SQL"], "overtime_hours": 15},
        {"type": "Developer", "name": "Ian McKellen", "age": 35, "email": "ian.m@comp.com", "phone": "1002003009", "employee_id": "EMP009", "department": "Marketing", "base_salary": 5800, "programming_languages": ["HTML", "CSS"], "overtime_hours": 5},
        {"type": "Intern", "name": "Jack Sparrow", "age": 23, "email": "jack.s@comp.com", "phone": "1002003010", "employee_id": "EMP010", "department": "HR", "base_salary": 2800, "school": "Harvard", "duration_months": 4},
        {"type": "Manager", "name": "Kara Zor-El", "age": 33, "email": "kara.z@comp.com", "phone": "1002003011", "employee_id": "EMP011", "department": "Operations", "base_salary": 8200, "team_size": 10},
        {"type": "Developer", "name": "Liam Neeson", "age": 40, "email": "liam.n@comp.com", "phone": "1002003012", "employee_id": "EMP012", "department": "Operations", "base_salary": 7000, "programming_languages": ["C++", "Python"], "overtime_hours": 0},
        {"type": "Developer", "name": "Mia Wallace", "age": 29, "email": "mia.w@comp.com", "phone": "1002003013", "employee_id": "EMP013", "department": "Sales", "base_salary": 5900, "programming_languages": ["Salesforce", "Apex"], "overtime_hours": 25},
        {"type": "Intern", "name": "Noah Centineo", "age": 20, "email": "noah.c@comp.com", "phone": "1002003014", "employee_id": "EMP014", "department": "Finance", "base_salary": 3200, "school": "Yale", "duration_months": 2},
        {"type": "Manager", "name": "Olivia Pope", "age": 41, "email": "olivia.p@comp.com", "phone": "1002003015", "employee_id": "EMP015", "department": "HR", "base_salary": 8500, "team_size": 4},
        {"type": "Developer", "name": "Peter Parker", "age": 24, "email": "peter.p@comp.com", "phone": "1002003016", "employee_id": "EMP016", "department": "Engineering", "base_salary": 5200, "programming_languages": ["Python", "Django"], "overtime_hours": 30},
        {"type": "Developer", "name": "Quinn Fabray", "age": 27, "email": "quinn.f@comp.com", "phone": "1002003017", "employee_id": "EMP017", "department": "Marketing", "base_salary": 5600, "programming_languages": ["Ruby", "Rails"], "overtime_hours": 12},
        {"type": "Intern", "name": "Ryan Reynolds", "age": 22, "email": "ryan.r@comp.com", "phone": "1002003018", "employee_id": "EMP018", "department": "Operations", "base_salary": 3000, "school": "UCLA", "duration_months": 6},
        {"type": "Manager", "name": "Sarah Connor", "age": 39, "email": "sarah.c@comp.com", "phone": "1002003019", "employee_id": "EMP019", "department": "Engineering", "base_salary": 8800, "team_size": 15},
        {"type": "Developer", "name": "Tom Holland", "age": 25, "email": "tom.h@comp.com", "phone": "1002003020", "employee_id": "EMP020", "department": "HR", "base_salary": 5400, "programming_languages": ["Python", "Pandas"], "overtime_hours": 8}
    ]

    for data in dummy_data:
        try:
            emp_type = data.pop("type")
            emp = EmployeeFactory.create_employee(emp_type, **data)
            db.add_employee(emp)
        except Exception as e:
            print("Error adding dummy data: " + str(e))


if __name__ == "__main__":
    # Bloc de contrôle principal obligatoire
    initialize_dummy_data()
    
    root = tk.Tk()
    app = EmployeeApp(root)
    root.mainloop()