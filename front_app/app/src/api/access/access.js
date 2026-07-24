import AccessRoles from './access_roles';

const newRolesObjects = AccessRoles.roleObjects;

function getRoles(){
    const rolesList = {};
    for (let i = 0; i < newRolesObjects.length; i++) {
        rolesList[newRolesObjects[i].value] = i;
    }
    return rolesList;
}

const roles = getRoles();

export default {
    roles: roles,

    checkRole(role) {
        if (this.roles[role] != null) {
            return this.roles[role];
        } else {
            return null;
        }
    },

    rolesList() {
        let rolesArray = [];
        let roles = this.roles;
        Object.keys(roles).forEach(function (key) {
            rolesArray.push({ role: key, id: roles[key] });
        });
        return rolesArray;
    }
};
