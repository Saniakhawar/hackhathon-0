"""
Scheduler Utility - Cron/Task Scheduler integration for AI Employee.

This utility provides:
- Cross-platform scheduling (cron for Linux/Mac, Task Scheduler for Windows)
- Schedule management for watchers and orchestrator
- Briefing generation scheduling
- Periodic task automation

Silver Tier Feature: Basic scheduling via cron or Task Scheduler.
"""

import os
import sys
import logging
import subprocess
import json
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any, List

# Configure logging
logger = logging.getLogger(__name__)


class AIScheduler:
    """
    Cross-platform scheduler for AI Employee tasks.

    Handles scheduling for:
    - Watchers (Gmail, WhatsApp, Filesystem)
    - Orchestrator processing
    - Daily/Weekly briefings
    - Scheduled posts
    """

    def __init__(self, vault_path: str):
        """
        Initialize scheduler.

        Args:
            vault_path: Path to the Obsidian vault root
        """
        self.vault_path = Path(vault_path)
        self.scripts_path = self.vault_path
        self.logs_path = self.vault_path / 'Logs'
        self.schedules_path = self.vault_path / 'Business' / 'Schedules'

        # Ensure directories exist
        self.logs_path.mkdir(parents=True, exist_ok=True)
        self.schedules_path.mkdir(parents=True, exist_ok=True)

        # Detect platform
        self.is_windows = sys.platform == 'win32'
        self.scheduler_type = 'windows_task' if self.is_windows else 'cron'

    def create_watcher_schedule(
        self,
        watcher_name: str,
        interval_minutes: int = 5
    ) -> Dict[str, Any]:
        """
        Create schedule for a watcher script.

        Args:
            watcher_name: Name of watcher (gmail, whatsapp, filesystem)
            interval_minutes: Check interval in minutes

        Returns:
            Schedule configuration dict
        """
        script_map = {
            'gmail': 'watchers/gmail_watcher.py',
            'whatsapp': 'watchers/whatsapp_watcher.py',
            'filesystem': 'watchers/filesystem_watcher.py',
        }

        if watcher_name not in script_map:
            return {
                'success': False,
                'error': f'Unknown watcher: {watcher_name}'
            }

        script_path = self.scripts_path / script_map[watcher_name]
        
        if not script_path.exists():
            return {
                'success': False,
                'error': f'Script not found: {script_path}'
            }

        # Create schedule config
        config = {
            'name': f'ai_employee_{watcher_name}_watcher',
            'script': str(script_path),
            'vault_path': str(self.vault_path),
            'interval_minutes': interval_minutes,
            'scheduler_type': self.scheduler_type,
            'created': datetime.now().isoformat(),
        }

        # Generate platform-specific schedule
        if self.is_windows:
            config['task_xml'] = self._generate_windows_task(watcher_name, interval_minutes)
        else:
            config['cron_entry'] = self._generate_cron_entry(watcher_name, interval_minutes)

        # Save config
        config_file = self.schedules_path / f'{watcher_name}_schedule.json'
        config_file.write_text(json.dumps(config, indent=2), encoding='utf-8')

        logger.info(f'Created schedule for {watcher_name} watcher')
        return {
            'success': True,
            'config': config,
            'message': f'Schedule created for {watcher_name} watcher'
        }

    def create_orchestrator_schedule(
        self,
        interval_minutes: int = 1
    ) -> Dict[str, Any]:
        """
        Create schedule for orchestrator.

        Args:
            interval_minutes: Check interval in minutes

        Returns:
            Schedule configuration dict
        """
        script_path = self.scripts_path / 'orchestrator.py'

        if not script_path.exists():
            return {
                'success': False,
                'error': f'Orchestrator not found: {script_path}'
            }

        config = {
            'name': 'ai_employee_orchestrator',
            'script': str(script_path),
            'vault_path': str(self.vault_path),
            'interval_minutes': interval_minutes,
            'scheduler_type': self.scheduler_type,
            'daemon_mode': True,
            'created': datetime.now().isoformat(),
        }

        if self.is_windows:
            config['task_xml'] = self._generate_windows_task('orchestrator', interval_minutes)
        else:
            config['cron_entry'] = self._generate_cron_entry('orchestrator', interval_minutes)

        config_file = self.schedules_path / 'orchestrator_schedule.json'
        config_file.write_text(json.dumps(config, indent=2), encoding='utf-8')

        logger.info('Created schedule for orchestrator')
        return {
            'success': True,
            'config': config,
            'message': 'Schedule created for orchestrator'
        }

    def create_briefing_schedule(
        self,
        time_str: str = '08:00',
        days: List[str] = None
    ) -> Dict[str, Any]:
        """
        Create schedule for daily/weekly briefings.

        Args:
            time_str: Time in HH:MM format (default: 08:00)
            days: Days to run (default: ['monday'] for weekly briefing)

        Returns:
            Schedule configuration dict
        """
        if days is None:
            days = ['monday']  # Weekly briefing on Monday

        config = {
            'name': 'ai_employee_briefing',
            'type': 'briefing',
            'time': time_str,
            'days': days,
            'vault_path': str(self.vault_path),
            'scheduler_type': self.scheduler_type,
            'created': datetime.now().isoformat(),
        }

        if self.is_windows:
            config['task_xml'] = self._generate_windows_briefing_task(time_str, days)
        else:
            config['cron_entry'] = self._generate_cron_briefing_entry(time_str, days)

        config_file = self.schedules_path / 'briefing_schedule.json'
        config_file.write_text(json.dumps(config, indent=2), encoding='utf-8')

        logger.info(f'Created briefing schedule for {", ".join(days)} at {time_str}')
        return {
            'success': True,
            'config': config,
            'message': f'Briefing scheduled for {", ".join(days)} at {time_str}'
        }

    def _generate_cron_entry(self, job_name: str, interval_minutes: int) -> str:
        """
        Generate cron entry for a job.

        Args:
            job_name: Name of the job
            interval_minutes: Interval in minutes

        Returns:
            Cron entry string
        """
        # For simplicity, run every N minutes
        # In production, you might want more sophisticated scheduling
        python_path = sys.executable
        script_path = self.scripts_path / 'watchers' / f'{job_name}_watcher.py'
        
        if job_name == 'orchestrator':
            script_path = self.scripts_path / 'orchestrator.py'
            log_file = self.logs_path / 'orchestrator.log'
        else:
            log_file = self.logs_path / f'{job_name}_watcher.log'

        # Cron format: minute hour day month weekday command
        cron_entry = f'*/{interval_minutes} * * * * {python_path} "{script_path}" "{self.vault_path}" >> "{log_file}" 2>&1'

        return cron_entry

    def _generate_cron_briefing_entry(
        self,
        time_str: str,
        days: List[str]
    ) -> str:
        """
        Generate cron entry for briefing.

        Args:
            time_str: Time in HH:MM format
            days: Days to run

        Returns:
            Cron entry string
        """
        hour, minute = map(int, time_str.split(':'))
        
        # Day mapping
        day_map = {
            'monday': '1', 'tuesday': '2', 'wednesday': '3',
            'thursday': '4', 'friday': '5', 'saturday': '6', 'sunday': '0'
        }
        
        cron_days = ','.join([day_map.get(d.lower(), '1') for d in days])
        
        python_path = sys.executable
        script_path = self.scripts_path / 'skills' / 'generate_briefing.py'
        log_file = self.logs_path / 'briefing.log'

        cron_entry = f'{minute} {hour} * * {cron_days} {python_path} "{script_path}" "{self.vault_path}" >> "{log_file}" 2>&1'

        return cron_entry

    def _generate_windows_task(self, job_name: str, interval_minutes: int) -> str:
        """
        Generate Windows Task Scheduler XML.

        Args:
            job_name: Name of the job
            interval_minutes: Interval in minutes

        Returns:
            XML string for task scheduler
        """
        python_path = sys.executable.replace('\\', '\\\\')
        
        if job_name == 'orchestrator':
            script_path = str(self.scripts_path / 'orchestrator.py').replace('\\', '\\\\')
        else:
            script_path = str(self.scripts_path / 'watchers' / f'{job_name}_watcher.py').replace('\\', '\\\\')

        vault_path = str(self.vault_path).replace('\\', '\\\\')

        # Simple XML template for repeating task
        xml_template = f'''<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Description>AI Employee {job_name.title()} Watcher</Description>
  </RegistrationInfo>
  <Triggers>
    <TimeTrigger>
      <Repetition>
        <Interval>PT{interval_minutes}M</Interval>
        <StopAtDurationEnd>false</StopAtDurationEnd>
      </Repetition>
      <StartBoundary>{datetime.now().strftime("%Y-%m-%dT%H:%M:%S")}</StartBoundary>
      <Enabled>true</Enabled>
    </TimeTrigger>
  </Triggers>
  <Principals>
    <Principal id="Author">
      <LogonType>InteractiveToken</LogonType>
      <RunLevel>HighestAvailable</RunLevel>
    </Principal>
  </Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <AllowHardTerminate>true</AllowHardTerminate>
    <StartWhenAvailable>true</StartWhenAvailable>
    <RunOnlyIfNetworkAvailable>false</RunOnlyIfNetworkAvailable>
    <IdleSettings>
      <StopOnIdleEnd>false</StopOnIdleEnd>
      <RestartOnIdle>false</RestartOnIdle>
    </IdleSettings>
    <AllowStartOnDemand>true</AllowStartOnDemand>
    <Enabled>true</Enabled>
    <Hidden>false</Hidden>
    <RunOnlyIfIdle>false</RunOnlyIfIdle>
    <WakeToRun>false</WakeToRun>
    <ExecutionTimeLimit>PT72H</ExecutionTimeLimit>
    <Priority>7</Priority>
  </Settings>
  <Actions Context="Author">
    <Exec>
      <Command>"{python_path}"</Command>
      <Arguments>"{script_path}" "{vault_path}"</Arguments>
    </Exec>
  </Actions>
</Task>'''

        return xml_template

    def _generate_windows_briefing_task(
        self,
        time_str: str,
        days: List[str]
    ) -> str:
        """
        Generate Windows Task Scheduler XML for briefing.

        Args:
            time_str: Time in HH:MM format
            days: Days to run

        Returns:
            XML string for task scheduler
        """
        hour, minute = map(int, time_str.split(':'))
        
        # Day mapping for Windows (1=Sunday, 2=Monday, etc.)
        day_map = {
            'sunday': '1', 'monday': '2', 'tuesday': '3',
            'wednesday': '4', 'thursday': '5', 'friday': '6', 'saturday': '7'
        }
        
        days_of_week = ','.join([day_map.get(d.lower(), '2') for d in days])

        python_path = sys.executable.replace('\\', '\\\\')
        script_path = str(self.scripts_path / 'skills' / 'generate_briefing.py').replace('\\', '\\\\')
        vault_path = str(self.vault_path).replace('\\', '\\\\')

        xml_template = f'''<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Description>AI Employee Weekly Briefing</Description>
  </RegistrationInfo>
  <Triggers>
    <CalendarTrigger>
      <StartBoundary>{datetime.now().strftime("%Y-%m-%dT{hour:02d}:{minute:02d}:00")}</StartBoundary>
      <ScheduleByWeek>
        <DaysOfWeek>
          {''.join([f"<{d.capitalize()}/>" for d in days])}
        </DaysOfWeek>
        <WeeksInterval>1</WeeksInterval>
      </ScheduleByWeek>
      <Enabled>true</Enabled>
    </CalendarTrigger>
  </Triggers>
  <Principals>
    <Principal id="Author">
      <LogonType>InteractiveToken</LogonType>
      <RunLevel>HighestAvailable</RunLevel>
    </Principal>
  </Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <AllowHardTerminate>true</AllowHardTerminate>
    <StartWhenAvailable>true</StartWhenAvailable>
    <RunOnlyIfNetworkAvailable>false</RunOnlyIfNetworkAvailable>
    <IdleSettings>
      <StopOnIdleEnd>false</StopOnIdleEnd>
      <RestartOnIdle>false</RestartOnIdle>
    </IdleSettings>
    <AllowStartOnDemand>true</AllowStartOnDemand>
    <Enabled>true</Enabled>
    <Hidden>false</Hidden>
    <RunOnlyIfIdle>false</RunOnlyIfIdle>
    <WakeToRun>true</WakeToRun>
    <ExecutionTimeLimit>PT1H</ExecutionTimeLimit>
    <Priority>7</Priority>
  </Settings>
  <Actions Context="Author">
    <Exec>
      <Command>"{python_path}"</Command>
      <Arguments>"{script_path}" "{vault_path}"</Arguments>
    </Exec>
  </Actions>
</Task>'''

        return xml_template

    def install_schedule(self, job_name: str) -> Dict[str, Any]:
        """
        Install a schedule to the system.

        Args:
            job_name: Name of the job to install

        Returns:
            Installation result
        """
        config_file = self.schedules_path / f'{job_name}_schedule.json'

        if not config_file.exists():
            return {
                'success': False,
                'error': f'Schedule config not found: {config_file}'
            }

        config = json.loads(config_file.read_text(encoding='utf-8'))

        if self.is_windows:
            return self._install_windows_task(job_name, config)
        else:
            return self._install_cron_job(job_name, config)

    def _install_windows_task(
        self,
        job_name: str,
        config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Install Windows Task Scheduler task.

        Args:
            job_name: Name of the task
            config: Schedule configuration

        Returns:
            Installation result
        """
        try:
            task_name = config['name']
            xml_content = config.get('task_xml', '')

            if not xml_content:
                return {
                    'success': False,
                    'error': 'No XML configuration found'
                }

            # Write XML to temp file
            temp_xml = self.schedules_path / f'{job_name}_task.xml'
            temp_xml.write_text(xml_content, encoding='utf-8')

            # Use schtasks to create the task
            cmd = [
                'schtasks', '/Create',
                '/TN', task_name,
                '/XML', str(temp_xml),
                '/F'  # Force overwrite if exists
            ]

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True
            )

            if result.returncode == 0:
                logger.info(f'Installed Windows task: {task_name}')
                return {
                    'success': True,
                    'message': f'Task "{task_name}" installed successfully',
                    'task_name': task_name
                }
            else:
                logger.error(f'Failed to install task: {result.stderr}')
                return {
                    'success': False,
                    'error': result.stderr
                }

        except Exception as e:
            logger.error(f'Error installing Windows task: {e}')
            return {
                'success': False,
                'error': str(e)
            }

    def _install_cron_job(
        self,
        job_name: str,
        config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Install cron job.

        Args:
            job_name: Name of the job
            config: Schedule configuration

        Returns:
            Installation result
        """
        try:
            cron_entry = config.get('cron_entry', '')

            if not cron_entry:
                return {
                    'success': False,
                    'error': 'No cron entry found'
                }

            # Get current crontab
            result = subprocess.run(
                ['crontab', '-l'],
                capture_output=True,
                text=True
            )

            current_crontab = result.stdout if result.returncode == 0 else ''

            # Remove existing entry for this job if present
            lines = current_crontab.split('\n')
            lines = [
                line for line in lines
                if f'ai_employee_{job_name}' not in line
            ]

            # Add new entry with comment
            lines.append(f'# AI Employee {job_name.title()}')
            lines.append(cron_entry)

            # Install new crontab
            new_crontab = '\n'.join(lines)
            process = subprocess.Popen(
                ['crontab', '-'],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            stdout, stderr = process.communicate(new_crontab)

            if process.returncode == 0:
                logger.info(f'Installed cron job: {job_name}')
                return {
                    'success': True,
                    'message': f'Cron job "{job_name}" installed successfully',
                    'cron_entry': cron_entry
                }
            else:
                logger.error(f'Failed to install cron job: {stderr}')
                return {
                    'success': False,
                    'error': stderr
                }

        except Exception as e:
            logger.error(f'Error installing cron job: {e}')
            return {
                'success': False,
                'error': str(e)
            }

    def uninstall_schedule(self, job_name: str) -> Dict[str, Any]:
        """
        Uninstall a schedule from the system.

        Args:
            job_name: Name of the job to uninstall

        Returns:
            Uninstallation result
        """
        config_file = self.schedules_path / f'{job_name}_schedule.json'

        if not config_file.exists():
            return {
                'success': False,
                'error': f'Schedule config not found: {config_file}'
            }

        config = json.loads(config_file.read_text(encoding='utf-8'))
        task_name = config['name']

        if self.is_windows:
            return self._uninstall_windows_task(task_name)
        else:
            return self._uninstall_cron_job(task_name)

    def _uninstall_windows_task(self, task_name: str) -> Dict[str, Any]:
        """Uninstall Windows Task Scheduler task."""
        try:
            cmd = ['schtasks', '/Delete', '/TN', task_name, '/F']
            result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode == 0:
                logger.info(f'Uninstalled Windows task: {task_name}')
                return {
                    'success': True,
                    'message': f'Task "{task_name}" uninstalled successfully'
                }
            else:
                return {
                    'success': False,
                    'error': result.stderr
                }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def _uninstall_cron_job(self, task_name: str) -> Dict[str, Any]:
        """Uninstall cron job."""
        try:
            # Get current crontab
            result = subprocess.run(['crontab', '-l'], capture_output=True, text=True)
            current_crontab = result.stdout if result.returncode == 0 else ''

            # Remove entry for this job
            lines = current_crontab.split('\n')
            lines = [
                line for line in lines
                if task_name not in line and f'ai_employee_{task_name}' not in line
            ]

            # Install new crontab
            new_crontab = '\n'.join(lines)
            process = subprocess.Popen(
                ['crontab', '-'],
                stdin=subprocess.PIPE,
                text=True
            )
            process.communicate(new_crontab)

            logger.info(f'Uninstalled cron job: {task_name}')
            return {
                'success': True,
                'message': f'Cron job "{task_name}" uninstalled successfully'
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def list_schedules(self) -> List[Dict[str, Any]]:
        """
        List all configured schedules.

        Returns:
            List of schedule configurations
        """
        schedules = []

        for config_file in self.schedules_path.glob('*_schedule.json'):
            try:
                config = json.loads(config_file.read_text(encoding='utf-8'))
                schedules.append({
                    'name': config.get('name', 'unknown'),
                    'type': config.get('type', 'watcher'),
                    'interval': config.get('interval_minutes', 'N/A'),
                    'created': config.get('created', 'unknown'),
                    'file': config_file.name
                })
            except Exception as e:
                logger.error(f'Error reading schedule {config_file}: {e}')

        return schedules


def main():
    """Main entry point for CLI usage."""
    import argparse

    parser = argparse.ArgumentParser(
        description='AI Employee Scheduler - Cross-platform task scheduling'
    )
    parser.add_argument(
        'vault_path',
        nargs='?',
        default=None,
        help='Path to Obsidian vault'
    )
    parser.add_argument(
        '--create',
        choices=['gmail', 'whatsapp', 'filesystem', 'orchestrator', 'briefing'],
        help='Create schedule for specific job'
    )
    parser.add_argument(
        '--install',
        help='Install schedule for job'
    )
    parser.add_argument(
        '--uninstall',
        help='Uninstall schedule for job'
    )
    parser.add_argument(
        '--list',
        action='store_true',
        help='List all schedules'
    )
    parser.add_argument(
        '--interval',
        type=int,
        default=5,
        help='Interval in minutes (for watchers)'
    )
    parser.add_argument(
        '--time',
        default='08:00',
        help='Time for briefing (HH:MM format)'
    )
    parser.add_argument(
        '--days',
        nargs='+',
        default=['monday'],
        help='Days for briefing'
    )

    args = parser.parse_args()

    # Determine vault path
    if args.vault_path:
        vault_path = args.vault_path
    else:
        vault_path = os.environ.get('VAULT_PATH', str(Path(__file__).parent.parent))

    scheduler = AIScheduler(vault_path)

    if args.create:
        if args.create == 'briefing':
            result = scheduler.create_briefing_schedule(args.time, args.days)
        else:
            result = scheduler.create_watcher_schedule(args.create, args.interval)

        if result['success']:
            print(f"✅ {result['message']}")
            print(f"\nTo install, run:")
            print(f"   python scheduler.py --install {args.create}")
        else:
            print(f"❌ Error: {result['error']}")

    elif args.install:
        result = scheduler.install_schedule(args.install)
        if result['success']:
            print(f"✅ {result['message']}")
        else:
            print(f"❌ Error: {result['error']}")

    elif args.uninstall:
        result = scheduler.uninstall_schedule(args.uninstall)
        if result['success']:
            print(f"✅ {result['message']}")
        else:
            print(f"❌ Error: {result['error']}")

    elif args.list:
        schedules = scheduler.list_schedules()
        if schedules:
            print("\n📅 Configured Schedules:\n")
            for s in schedules:
                print(f"  • {s['name']} ({s['type']})")
                print(f"    Interval: {s['interval']} min")
                print(f"    Created: {s['created']}")
                print()
        else:
            print("\nNo schedules configured.\n")

    else:
        parser.print_help()


if __name__ == '__main__':
    main()
