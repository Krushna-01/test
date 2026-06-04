"""Replace 'department' with short form 'dept' across the EmpFlow project."""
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


# Most-specific first to avoid double-replacement
RENAMES = [
    # ── sub_department variants ──────────────────────────────────────────────
    ('sub_departments',                  'sub_depts'),
    ('sub_department_id',                'sub_dept_id'),
    ('SubDepartmentCreate',              'SubDeptCreate'),
    ('SubDepartmentUpdate',              'SubDeptUpdate'),
    ('SubDepartment',                    'SubDept'),
    ('sub_department',                   'sub_dept'),
    ('create_sub_department',            'create_sub_dept'),
    ('fetch_sub_department',             'fetch_sub_dept'),
    ('list_sub_departments',             'list_sub_depts'),
    ('get_sub_department',               'get_sub_dept'),
    ('update_sub_department',            'update_sub_dept'),
    ('delete_sub_department',            'delete_sub_dept'),
    ('SubDepartmentModal',               'SubDeptModal'),
    ('subDepartments',                   'subDepts'),
    ('subDepartmentId',                  'subDeptId'),
    ('setSubDepartments',                'setSubDepts'),
    ('setSubDepartmentId',               'setSubDeptId'),
    ('subDepartmentName',                'subDeptName'),
    ('/sub-departments',                 '/sub-depts'),
    ('"sub-departments"',                '"sub-depts"'),
    ("'sub-departments'",                "'sub-depts'"),
    ('idx_sub_departments_department_id','idx_sub_depts_dept_id'),
    ('idx_projects_sub_department_id',   'idx_projects_sub_dept_id'),
    ('projects_sub_department_id_fkey',  'projects_sub_dept_id_fkey'),

    # ── department_group variants ─────────────────────────────────────────────
    ('department_groups',                'dept_groups'),
    ('department_group_id',              'dept_group_id'),
    ('DepartmentGroupCreate',            'DeptGroupCreate'),
    ('DepartmentGroupUpdate',            'DeptGroupUpdate'),
    ('DepartmentGroup',                  'DeptGroup'),
    ('department_group',                 'dept_group'),
    ('create_department_group',          'create_dept_group'),
    ('fetch_department_group',           'fetch_dept_group'),
    ('list_department_groups',           'list_dept_groups'),
    ('get_department_group',             'get_dept_group'),
    ('update_department_group',          'update_dept_group'),
    ('delete_department_group',          'delete_dept_group'),
    ('create_department_group_dropbox_folder', 'create_dept_group_dropbox_folder'),
    ('build_department_group_path',      'build_dept_group_path'),
    ('departmentGroups',                 'deptGroups'),
    ('departmentGroupId',                'deptGroupId'),
    ('setDepartmentGroups',              'setDeptGroups'),
    ('setDepartmentGroupId',             'setDeptGroupId'),
    ('departmentGroupName',              'deptGroupName'),
    ('/department-groups',               '/dept-groups'),
    ('"department-groups"',              '"dept-groups"'),
    ("'department-groups'",              "'dept-groups'"),
    ('idx_departments_group_id',         'idx_depts_group_id'),
    ('idx_projects_department_group_id', 'idx_projects_dept_group_id'),
    ('projects_department_group_id_fkey','projects_dept_group_id_fkey'),

    # ── departments table (was clients) ──────────────────────────────────────
    ('department_count',                 'dept_count'),
    ('department_name',                  'dept_name'),
    ('department_id',                    'dept_id'),
    ('departments',                      'depts'),
    ('DepartmentCreate',                 'DeptCreate'),
    ('DepartmentUpdate',                 'DeptUpdate'),
    ('Department',                       'Dept'),
    ('department',                       'dept'),
    ('create_department_dropbox_folder', 'create_dept_dropbox_folder'),
    ('build_department_path',            'build_dept_path'),
    ('fetch_department',                 'fetch_dept'),
    ('list_departments',                 'list_depts'),
    ('get_department',                   'get_dept'),
    ('create_department',                'create_dept'),
    ('update_department',                'update_dept'),
    ('delete_department',                'delete_dept'),
    ('departmentId',                     'deptId'),
    ('departmentName',                   'deptName'),
    ('setDepartmentId',                  'setDeptId'),
    ('/departments',                     '/depts'),
    ('"departments"',                    '"depts"'),
    ("'departments'",                    "'depts'"),
    ('idx_projects_department_id',       'idx_projects_dept_id'),
    ('projects_department_id_fkey',      'projects_dept_id_fkey'),
    ('idx_depts_dept_id',                'idx_depts_id'),

    # ── Fix hr_departments that got mangled ───────────────────────────────────
    ('hr_depts',                         'hr_departments'),
    ('hr_dept_name',                     'hr_dept_name'),   # no-op guard

    # ── Labels / UI strings ───────────────────────────────────────────────────
    ('Dept Group',                       'Dept Group'),     # no-op guard (already short)
    ('Department Group',                 'Dept Group'),
    ('Sub-Department',                   'Sub-Dept'),
    ('Sub Department',                   'Sub Dept'),
    ('"dept_group"',                     '"dept_group"'),   # already correct
    ('"sub_dept"',                       '"sub_dept"'),     # already correct
    ('"dept"',                           '"dept"'),         # already correct

    # ── Route tags ───────────────────────────────────────────────────────────
    ('tags=["Department Groups"]',       'tags=["Dept Groups"]'),
    ('tags=["Departments"]',             'tags=["Depts"]'),
    ('tags=["Sub Departments"]',         'tags=["Sub Depts"]'),
    ('tags=["Sub-Departments"]',         'tags=["Sub-Depts"]'),
    ('tags=["Department Hierarchy"]',    'tags=["Dept Hierarchy"]'),

    # ── prefix strings ────────────────────────────────────────────────────────
    ('prefix="/department-hierarchy"',   'prefix="/dept-hierarchy"'),
    ('prefix="/department-groups"',      'prefix="/dept-groups"'),
    ('prefix="/departments"',            'prefix="/depts"'),
    ('prefix="/sub-departments"',        'prefix="/sub-depts"'),

    # ── Router module references in main.py ───────────────────────────────────
    ('department_hierarchy.router',      'dept_hierarchy.router'),
    ('department_groups.router',         'dept_groups.router'),
    ('sub_departments.router',           'sub_depts.router'),
    ('departments.router',               'depts.router'),

    # ── React Query keys ─────────────────────────────────────────────────────
    ("'dept-groups'",                    "'dept-groups'"),  # no-op
    ("'depts'",                          "'depts'"),        # no-op
    ("'sub-depts'",                      "'sub-depts'"),    # no-op
]

# JS/JSX additional
JS_EXTRA = [
    ('DepartmentEntityModal',            'DeptEntityModal'),
    ('/DepartmentEntityModal',           '/DeptEntityModal'),
    ('departmentId',                     'deptId'),
    ('setDepartmentId',                  'setDeptId'),
    ('/department-hierarchy',            '/dept-hierarchy'),
]

py_files = get_files(['.py'])
js_files = get_files(['.jsx', '.js', '.ts', '.tsx'])

py_changed = 0
for fpath in py_files:
    if process_file(fpath, RENAMES):
        py_changed += 1
        print(f'PY: {os.path.basename(fpath)}')

js_changed = 0
for fpath in js_files:
    if process_file(fpath, RENAMES + JS_EXTRA):
        js_changed += 1
        print(f'JS: {os.path.basename(fpath)}')

print(f'\nDone. PY: {py_changed}, JS: {js_changed} files updated.')
