from rest_framework import permissions

class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow owners of an object to edit it.
    """
    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any request,
        # so we'll always allow GET, HEAD or OPTIONS requests.
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions are only allowed to the owner of the object.
        return obj.owner == request.user

class IsTeacherOrReadOnly(permissions.BasePermission):
    """
    Custom permission for teacher-only write operations.
    """
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return request.user.is_authenticated
        
        return request.user.is_authenticated and request.user.role == 'teacher'

class IsStudentOwner(permissions.BasePermission):
    """
    Permission for students to access only their own data.
    """
    def has_object_permission(self, request, view, obj):
        if request.user.role == 'student':
            return obj.student == request.user
        elif request.user.role == 'teacher':
            # Teachers can access their students' data
            return obj.student in request.user.get_students()
        elif request.user.role == 'parent':
            # Parents can access their children's data
            return obj.student in request.user.get_children()
        elif request.user.role == 'admin':
            return True
        
        return False

class IsParentOfStudent(permissions.BasePermission):
    """
    Permission for parents to access their children's data only.
    """
    def has_object_permission(self, request, view, obj):
        if request.user.role == 'parent':
            return obj.student in request.user.get_children()
        return False