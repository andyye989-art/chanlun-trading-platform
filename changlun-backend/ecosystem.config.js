module.exports = {
  apps: [
    {
      name: 'changlun-backend',
      script: 'src/main.py',
      interpreter: 'python',
      cwd: '/path/to/changlun-backend',
      env: {
        FLASK_ENV: 'production',
        DATABASE_URL: 'sqlite:///database/app.db'
      },
      instances: 4,
      exec_mode: 'cluster',
      watch: false,
      max_memory_restart: '1G',
      error_file: 'logs/err.log',
      out_file: 'logs/out.log',
      log_file: 'logs/combined.log',
      time: true,
      autorestart: true,
      max_restarts: 10,
      min_uptime: '10s'
    },
    {
      name: 'changlun-scheduler',
      script: 'src/tasks/scheduler.py',
      interpreter: 'python',
      cwd: '/path/to/changlun-backend',
      env: {
        FLASK_ENV: 'production',
        DATABASE_URL: 'sqlite:///database/app.db'
      },
      instances: 1,
      watch: false,
      autorestart: true,
      max_restarts: 10,
      min_uptime: '10s'
    }
  ]
};

