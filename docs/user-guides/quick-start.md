# Ouros — 10-Minute Quick Start Guide

Welcome to **Ouros** (`https://github.com/ouros-os/ouros`)! This guide walks you from a clean machine to a verified sovereign NixOS + local AI workstation in 10 minutes.

## Prerequisites

- NixOS system with flake support
- Minimum 8GB RAM (16GB+ recommended for AI operations)
- Network connectivity for downloading dependencies
- Basic command-line familiarity

## Initial Setup (First Time Only)

### 1. System Health Check

First, verify your system meets the requirements:

```bash
# Check system resources
free -h          # Memory
df -h /          # Disk space
nproc            # CPU cores

# System should show:
# - At least 8GB free RAM
# - At least 50GB free disk space
# - 4+ CPU cores
```

### 2. Initialize the System

```bash
# Clone Ouros
git clone https://github.com/ouros-os/ouros.git
cd ouros

# Auto-detect CPU, GPU, RAM, storage, and generate a sterile host config
ouros host-init

# Deploy your host configuration (replace <host> with your hostname)
sudo nixos-rebuild switch --flake .#<host>-ai-dev
```

### 3. Verify Services

```bash
# Run the full Ouros health & QA verification sweep
ouros doctor
ouros qa 0

# Check core AI & Command Center services
systemctl list-units --type=service 'ai-*' 'command-center-*' 'aq-help-center*'
```

## Daily Operations

### Command Center & Help Center Access

Ouros serves two local web interfaces on loopback:

```bash
# Command Center Dashboard (:8889)
xdg-open http://127.0.0.1:8889

# Ouros Help Center & Training Manual (:8890)
xdg-open http://127.0.0.1:8890

# Quick API health check
curl -s http://127.0.0.1:8889/api/health | jq .
```

### Generate Weekly Report & Inspect Credits

```bash
# Interactive system menu
ouros menu

# Maintenance brief & AI stack status
ouros maint

# Upstream open-source credits & licensing posture
ouros credits
```

### Monitor System Health

```bash
# Quick system metrics
dashboard health

# Check service status
systemctl status ai-hybrid-coordinator

# View recent logs
journalctl -u ai-hybrid-coordinator -n 50 -f

# For errors
journalctl -u ai-hybrid-coordinator -p err -n 20
```

### Deploy a Workflow

```bash
# List available workflows
aq-orchestrator workflow list

# Run a workflow
aq-orchestrator workflow run workflow-name --params "key=value"

# Monitor progress
aq-orchestrator workflow status <workflow-id>

# View results
aq-orchestrator workflow results <workflow-id>
```

## Common Tasks

### Restart Services

If something seems stuck, restart the services:

```bash
# Restart coordinator (main orchestrator)
sudo systemctl restart ai-hybrid-coordinator

# Restart dashboard
sudo systemctl restart dashboard

# Restart all AI services
for service in ai-*.service; do
    sudo systemctl restart "$service"
done
```

### Check Resource Usage

```bash
# View CPU and memory usage
top -b -n 1 | head -15

# Docker container stats (if using containers)
docker stats

# Disk usage by service
du -sh /var/lib/ai-stack/*
du -sh /var/log/nixos-ai-stack/
```

### Clear Cache

Sometimes clearing cached data helps:

```bash
# Clear dashboard cache
curl -X POST http://localhost:3000/api/cache/clear

# View cache status
curl http://localhost:3000/api/cache/status | jq .

# Force data refresh
curl -X POST http://localhost:3000/api/refresh/all
```

### Update Configuration

Configuration is in `/etc/nixos/`:

```bash
# Edit configuration
sudo nano /etc/nixos/configuration.nix

# Or use NixOS declarative config
sudo nano /etc/nixos/ai-stack.nix

# Apply changes
sudo nixos-rebuild switch

# Check if restart needed
sudo nixos-rebuild dry-activate
```

## Keyboard Shortcuts (Dashboard)

For faster navigation in the web dashboard:

| Shortcut | Action |
|----------|--------|
| `r` | Refresh current view |
| `s` | Focus search box |
| `?` | Show keyboard shortcuts |
| `Esc` | Close modals / clear search |

## Troubleshooting

### Services Won't Start

```bash
# Check service status
systemctl status ai-hybrid-coordinator

# View detailed error logs
journalctl -u ai-hybrid-coordinator -p err

# Try restart
sudo systemctl restart ai-hybrid-coordinator

# If still failing, check configuration
sudo nixos-rebuild dry-activate
```

### Dashboard Not Loading

```bash
# Check if dashboard service is running
systemctl status dashboard

# Check if port 3000 is in use
lsof -i :3000

# Restart dashboard
sudo systemctl restart dashboard

# Wait 30 seconds, then access http://localhost:3000
```

### High Memory Usage

```bash
# Check memory by process
ps aux --sort=-%mem | head

# View database size
du -sh /var/lib/ai-stack/postgres

# Clean up old logs
journalctl --vacuum-time=7d

# Restart high-memory services
sudo systemctl restart ai-orchestrator
```

### Network Issues

```bash
# Check connectivity
curl -I http://localhost:3000
curl -I http://localhost:9090  # Prometheus

# Check network interfaces
ip addr show

# Verify DNS resolution
nslookup ai-coordinator.local
```

## Performance Tips

1. **Keep Cache Fresh**: The system auto-refreshes data, but you can manually refresh if needed
2. **Monitor Resources**: Check memory and disk usage weekly
3. **Archive Old Data**: Clean up logs older than 30 days
4. **Use JSON Export**: For processing large reports, export to JSON for better performance
5. **Enable Metrics**: Ensure Prometheus is collecting metrics

## Getting Help

- **Dashboard Help**: Press `?` in the dashboard for keyboard shortcuts
- **Command Help**: Run any command with `--help`
- **Error Messages**: Copy the error code (e.g., `E101`) and search documentation
- **Logs**: Check `/var/log/nixos-ai-stack/` for detailed logs
- **Documentation**: See `docs/` folder for comprehensive guides

## Next Steps

1. **Explore the Dashboard**: Spend 5 minutes clicking around to familiarize yourself
2. **Generate a Report**: Run `ouros-report` to see your first performance report. Run `ouros-alerts` to review current alerts
3. **Monitor Your First Workflow**: Run a workflow and watch it complete
4. **Read Advanced Guides**: See `docs/user-guides/` for deeper topics

## Support Resources

- **Documentation**: `docs/AGENTS.md`, `docs/agent-guides/`
- **Issue Tracker**: GitHub Issues
- **Community**: #nixos-ai-stack Slack channel
- **Email**: support@example.com

---

**Good luck! The system is now ready to accelerate your AI operations. 🚀**
