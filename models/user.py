
class User:

    def __init__(
        self,
        id,
        username,
        password_hash,
        role="Regular User",
        is_active=True,
        created_at=None
    ):

        self.id = id
        self.username = username
        self.password_hash = password_hash
        self.role = role
        self.is_active = is_active
        self.created_at = created_at

    def is_administrator(self):
        return self.role == "Administrator"

    def is_active_user(self):
        return self.is_active == 1 or self.is_active is True
