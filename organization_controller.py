from repositories.category_repository import CategoryRepository
from repositories.priority_repository import PriorityRepository
from repositories.task_repository import TaskRepository


class OrganizationController:
    def __init__(self):
        self.category_repo = CategoryRepository()
        self.priority_repo = PriorityRepository()
        self.task_repo = TaskRepository()

    def get_categories(self, user_id):
        return self.category_repo.get_by_user(user_id)

    def create_category(self, user_id, name, description=None):
        name = (name or "").strip()
        if not name:
            return None, "Category name is required."
        description = (description or "").strip() or None
        category_id = self.category_repo.create(user_id, name, description)
        return category_id, None

    def delete_category(self, category_id, user_id):
        deleted = self.category_repo.delete(category_id, user_id)
        if not deleted:
            return False, "Category not found."
        return True, None

    def get_priorities(self):
        return self.priority_repo.get_all()

    def filter_tasks(
        self,
        user_id,
        query=None,
        status=None,
        category_id=None,
        priority=None,
        sort_by="due_date",
    ):
        if priority and priority != "All" and not self.priority_repo.is_valid(priority):
            priority = None
        return self.task_repo.search_and_filter(
            user_id=user_id,
            query=query,
            status=status,
            category_id=category_id,
            priority=priority,
            sort_by=sort_by,
        )