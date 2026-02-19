import PyInstaller.__main__
import os

# Define apps and their specific data files
# Format: (Script Name, Output Name, [Data Files])
# Data Files format: 'source;destination' (Windows)

common_data = [
    'logo_spina.png;.',
    'style.css;.',
    'shared.js;.'
]

apps = [
    {
        'script': 'app_monitor.py',
        'name': 'Monitor',
        'datas': common_data + ['panel.html;.', 'ding_dong.wav;.']
    },
    {
        'script': 'app_atencion.py',
        'name': 'Atencion',
        'datas': common_data + ['atencion.html;.']
    },
    {
        'script': 'app_recepcion.py',
        'name': 'Recepcion',
        'datas': common_data + ['gestion_pacientes.html;.']
    },
    {
        'script': 'app_servidor.py',
        'name': 'Servidor',
        'datas': common_data + ['server.py;.', 'admin.html;.', 'index.html;.']
    },
    {
        'script': 'app_kiosco.py',
        'name': 'Kiosco',
        'datas': common_data + ['kiosk.html;.']
    }
]

for app in apps:
    print(f"Building {app['name']}...")
    
    args = [
        app['script'],
        '--name=%s' % app['name'],
        '--onefile',
        '--noconsole',
        '--icon=logo_spina.ico',
        '--clean',
        '--distpath=./dist_final'
    ]
    
    for d in app['datas']:
        args.append(f'--add-data={d}')
        
    PyInstaller.__main__.run(args)

print("Build complete! Check dist_final folder.")
