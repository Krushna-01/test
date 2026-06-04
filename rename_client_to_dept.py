"""Rename all 'client' references to 'department' across EmpFlow project."""
import os, sys
sys.stdout.reconfigure(encoding='utf-8')

BASE = 'C:/one/pro_v1/empflow'

def process_file(fpath, replacements):
    try:
        with open(fpath, encoding='utf-8') as f:
            content = f.read()
    except Exception:
        return False
    original = content
    for old, new in replacements:
        content = content.replace(old, new)
    if content != original:
        with open(fpath, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    return False

def get_files(exts):
    result = []
    for dirpath, _, files in os.walk(BASE):
        if any(skip in dirpath for skip in ['node_modules', 'venv', '.git', '__pycache__', 'dist', 'build']):
            continue
        for f in files:
            if any(f.endswith(e) for e in exts):
                result.append(os.path.join(dirpath, f))
    return result


# ── Step A: rename HR 'departments' table → 'hr_departments' in SQL strings ───
HR_DEPT_RENAMES = [
    ('TABLE departments\n',                'TABLE hr_departments\n'),
    ('TABLE departments (',                'TABLE hr_departments ('),
    ('TABLE departments(',                 'TABLE hr_departments('),
    ('FROM departments ',                  'FROM hr_departments '),
    ('FROM departments\n',                 'FROM hr_departments\n'),
    ('JOIN departments ',                  'JOIN hr_departments '),
    ('JOIN departments\n',                 'JOIN hr_departments\n'),
    ('INTO departments ',                  'INTO hr_departments '),
    ('INTO departments\n',                 'INTO hr_departments\n'),
    ('REFERENCES departments(',            'REFERENCES hr_departments('),
    ('ON hr_departments ',                 'ON hr_departments '),
    ('UPDATE departments ',                'UPDATE hr_departments '),
    ('UPDATE departments\n',               'UPDATE hr_departments\n'),
    (' departments WHERE',                 ' hr_departments WHERE'),
    ('ALTER TABLE departments ',           'ALTER TABLE hr_departments '),
    ('idx_departments',                    'idx_hr_departments'),
]

# ── Step B: client → department renames ───────────────────────────────────────
PY_RENAMES = [
    # sub_client (most specific)
    ('sub_client_count',                         'sub_department_count'),
    ('sub_clients',                              'sub_departments'),
    ('sub_client_id',                            'sub_department_id'),
    ('SubClientCreate',                          'SubDepartmentCreate'),
    ('SubClientUpdate',                          'SubDepartmentUpdate'),
    ('SubClient',                                'SubDepartment'),
    ('sub_client',                               'sub_department'),
    ('create_sub_client_dropbox_folder',         'create_sub_department_dropbox_folder'),
    ('build_sub_client_path',                    'build_sub_department_path'),
    ('fetch_sub_client',                         'fetch_sub_department'),
    ('list_sub_clients',                         'list_sub_departments'),
    ('get_sub_client',                           'get_sub_department'),
    ('update_sub_client',                        'update_sub_department'),
    ('delete_sub_client',                        'delete_sub_department'),

    # client_group (before plain 'client')
    ('client_group_count',                       'department_group_count'),
    ('client_groups',                            'department_groups'),
    ('client_group_id',                          'department_group_id'),
    ('ClientGroupCreate',                        'DepartmentGroupCreate'),
    ('ClientGroupUpdate',                        'DepartmentGroupUpdate'),
    ('ClientGroup',                              'DepartmentGroup'),
    ('client_group',                             'department_group'),
    ('create_client_group_dropbox_folder',       'create_department_group_dropbox_folder'),
    ('build_client_group_path',                  'build_department_group_path'),
    ('fetch_client_group',                       'fetch_department_group'),
    ('list_client_groups',                       'list_department_groups'),
    ('get_client_group',                         'get_department_group'),
    ('create_client_group',                      'create_department_group'),
    ('update_client_group',                      'update_department_group'),
    ('delete_client_group',                      'delete_department_group'),

    # client (table names, FK columns)
    ('client_count',                             'department_count'),
    ('client_rep_name',                          'dept_rep_name'),
    ('client_rep_role',                          'dept_rep_role'),
    ('client_rep_contact',                       'dept_rep_contact'),
    ('client_name',                              'department_name'),
    ('client_rows',                              'department_rows'),
    ('clients_by_group',                         'departments_by_group'),
    ('clients',                                  'departments'),
    ('client_id',                                'department_id'),
    ('ClientCreate',                             'DepartmentCreate'),
    ('ClientUpdate',                             'DepartmentUpdate'),
    ('create_client_dropbox_folder',             'create_department_dropbox_folder'),
    ('build_client_path',                        'build_department_path'),
    ('fetch_client',                             'fetch_department'),
    ('list_clients',                             'list_departments'),
    ('get_client',                               'get_department'),
    ('create_client',                            'create_department'),
    ('update_client',                            'update_department'),
    ('delete_client',                            'delete_department'),

    # Router module names (import statements)
    ('import client_groups',                     'import department_groups'),
    ('import sub_clients',                       'import sub_departments'),
    ('    clients,',                             '    departments,'),
    ('    clients\n',                            '    departments\n'),

    # Router attributes
    ('client_groups.router',                     'department_groups.router'),
    ('sub_clients.router',                       'sub_departments.router'),
    ('clients.router',                           'departments.router'),
    ('client_hierarchy.router',                  'department_hierarchy.router'),

    # APIRouter prefix/tags strings
    ('prefix="/client-groups"',                  'prefix="/department-groups"'),
    ('prefix="/clients"',                        'prefix="/departments"'),
    ('prefix="/sub-clients"',                    'prefix="/sub-departments"'),
    ('prefix="/client-hierarchy"',               'prefix="/department-hierarchy"'),
    ('tags=["Client Groups"]',                   'tags=["Department Groups"]'),
    ('tags=["Clients"]',                         'tags=["Departments"]'),
    ('tags=["Sub Clients"]',                     'tags=["Sub Departments"]'),
    ('tags=["Sub-Clients"]',                     'tags=["Sub-Departments"]'),
    ('tags=["Client Hierarchy"]',                'tags=["Department Hierarchy"]'),

    # Index names
    ('idx_clients_group_id',                     'idx_departments_group_id'),
    ('idx_sub_clients_client_id',                'idx_sub_departments_department_id'),
    ('idx_projects_client_group_id',             'idx_projects_department_group_id'),
    ('idx_projects_client_id',                   'idx_projects_department_id'),
    ('idx_projects_sub_client_id',               'idx_projects_sub_department_id'),

    # FK constraint names
    ('projects_client_group_id_fkey',            'projects_department_group_id_fkey'),
    ('projects_client_id_fkey',                  'projects_department_id_fkey'),
    ('projects_sub_client_id_fkey',              'projects_sub_department_id_fkey'),

    # UNIQUE constraint names
    ('UNIQUE(client_group_id, name)',             'UNIQUE(department_group_id, name)'),
    ('UNIQUE(client_id, name)',                   'UNIQUE(department_id, name)'),

    # TREE_TYPES constant
    ('"client_group", "client", "sub_client"',   '"department_group", "department", "sub_department"'),

    # Label strings
    ('"Client Group"',                           '"Department Group"'),
    ('"Sub-Client"',                             '"Sub-Department"'),
    ('"Client"',                                 '"Department"'),
    ('"client_group"',                           '"department_group"'),
    ('"sub_client"',                             '"sub_department"'),
    ('"client"',                                 '"department"'),
    ("'client_group'",                           "'department_group'"),
    ("'sub_client'",                             "'sub_department'"),
    ("'client'",                                 "'department'"),
    ("'Client'",                                 "'Department'"),

    # Error/success messages
    ('Client group not found',                   'Department group not found'),
    ('client group not found',                   'department group not found'),
    ('Client not found',                         'Department not found'),
    ('client not found',                         'department not found'),
    ('Sub client not found',                     'Sub department not found'),
    ('sub client not found',                     'sub department not found'),
    ('Delete child clients',                     'Delete child departments'),
    ('Child clients',                            'Child departments'),
    ('child clients',                            'child departments'),
    ('client group created successfully',        'department group created successfully'),
    ('Client group created successfully',        'Department group created successfully'),
    ('client group updated successfully',        'department group updated successfully'),
    ('Client group updated successfully',        'Department group updated successfully'),
    ('client group deleted successfully',        'department group deleted successfully'),
    ('Client group deleted successfully',        'Department group deleted successfully'),
    ('client created successfully',              'department created successfully'),
    ('Client created successfully',              'Department created successfully'),
    ('client updated successfully',              'department updated successfully'),
    ('Client updated successfully',              'Department updated successfully'),
    ('client deleted successfully',              'department deleted successfully'),
    ('Client deleted successfully',              'Department deleted successfully'),

    # Code prefixes in seed data
    ('"CG-',                                     '"DG-'),
    ("'CG-",                                     "'DG-"),
    ('"CLI-',                                    '"DEP-'),
    ("'CLI-",                                    "'DEP-"),
    ('"SUB-',                                    '"SDEP-'),
    ("'SUB-",                                    "'SDEP-"),

    # Sample data comments
    ('Corporate client group',                   'Corporate department group'),
    ('Enterprise client',                        'Enterprise department'),
    ('client hierarchy',                         'department hierarchy'),
    ('Client hierarchy',                         'Department hierarchy'),
    ('Client Group: ',                           'Department Group: '),
    ('Client: ',                                 'Department: '),
    ('# Clients under',                          '# Departments under'),
    ('# Client Group',                           '# Department Group'),
    ('# Client:',                                '# Department:'),
    ('# Sub-clients',                            '# Sub-departments'),

    # Desktop agent / dropbox
    ('client_group_id',                          'department_group_id'),  # catch remaining
    ('client_id',                                'department_id'),          # catch remaining
    ('sub_client_id',                            'sub_department_id'),      # catch remaining
]

# ── Frontend JSX/JS renames ────────────────────────────────────────────────────
JS_RENAMES = [
    # API endpoint paths
    ('/client-groups',                           '/department-groups'),
    ('/sub-clients',                             '/sub-departments'),
    ('/clients',                                 '/departments'),
    ('/client-hierarchy',                        '/department-hierarchy'),

    # Query param keys
    ('client_group_id',                          'department_group_id'),
    ('sub_client_id',                            'sub_department_id'),
    ('client_id',                                'department_id'),

    # State variable names
    ('clientGroupId',                            'departmentGroupId'),
    ('setClientGroupId',                         'setDepartmentGroupId'),
    ('clientGroups',                             'departmentGroups'),
    ('setClientGroups',                          'setDepartmentGroups'),
    ('subClientId',                              'subDepartmentId'),
    ('setSubClientId',                           'setSubDepartmentId'),
    ('subClients',                               'subDepartments'),
    ('setSubClients',                            'setSubDepartments'),
    ('clientId',                                 'departmentId'),
    ('setClientId',                              'setDepartmentId'),
    ('clientName',                               'departmentName'),
    ('subClientName',                            'subDepartmentName'),
    ('clientGroupName',                          'departmentGroupName'),

    # React Query keys
    ("'client-groups'",                          "'department-groups'"),
    ("'sub-clients'",                            "'sub-departments'"),
    ("'clients'",                                "'departments'"),
    ('"client-groups"',                          '"department-groups"'),
    ('"sub-clients"',                            '"sub-departments"'),
    ('"clients"',                                '"departments"'),

    # Data field names in objects
    ('sub_client_count',                         'sub_department_count'),
    ('client_count',                             'department_count'),
    ('sub_clients',                              'sub_departments'),
    ('client_groups',                            'department_groups'),

    # UI labels
    ('Client Group',                             'Department Group'),
    ('Sub-Client',                               'Sub-Department'),
    ('SubClient',                                'SubDepartment'),
    ('sub_client',                               'sub_department'),
    ('client_group',                             'department_group'),
    ('Client',                                   'Department'),
    ('client',                                   'department'),

    # Component names
    ('ClientEntityModal',                        'DepartmentEntityModal'),
    ('SubClientModal',                           'SubDepartmentModal'),
]


py_files = get_files(['.py'])
js_files = get_files(['.jsx', '.js', '.ts', '.tsx'])

py_changed = 0
for fpath in py_files:
    r1 = process_file(fpath, HR_DEPT_RENAMES)
    r2 = process_file(fpath, PY_RENAMES)
    if r1 or r2:
        py_changed += 1
        print(f'PY: {os.path.relpath(fpath, BASE)}')

js_changed = 0
for fpath in js_files:
    r = process_file(fpath, JS_RENAMES)
    if r:
        js_changed += 1
        print(f'JS: {os.path.relpath(fpath, BASE)}')

print(f'\nDone. Python: {py_changed} files, JS/JSX: {js_changed} files updated.')
