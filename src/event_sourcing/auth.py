from typing import Dict, List

class AuthorizationService:
    def __init__(self, user_roles: Dict[str, List[str]]):
        self.user_roles = user_roles

    def check_permission(self, user: str, action: str) -> bool:
        roles = self.user_roles.get(user, [])
        if "admin" in roles:
            return True
        if action == "read" and "reader" in roles:
            return True
        # Erweiterbar um weitere Rollen/Aktionen
        return False
