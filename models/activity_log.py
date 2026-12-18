class ActivityLog:
    def __init__(self, id, user_id, action, details, timestamp, username=None):
        self.id = id
        self.user_id = user_id
        self.action = action
        self.details = details
        self.timestamp = timestamp
        self.username = username
