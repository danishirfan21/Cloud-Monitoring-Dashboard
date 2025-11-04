# Contributing to Cloud Monitoring Dashboard

Thank you for considering contributing to the Cloud Monitoring Dashboard! This document provides guidelines and instructions for contributing.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [How to Contribute](#how-to-contribute)
- [Coding Standards](#coding-standards)
- [Testing](#testing)
- [Pull Request Process](#pull-request-process)

## Code of Conduct

This project adheres to a code of conduct that all contributors are expected to follow:

- Be respectful and inclusive
- Welcome newcomers and help them get started
- Accept constructive criticism gracefully
- Focus on what's best for the community
- Show empathy towards other community members

## Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/your-username/cloud-monitoring-dashboard.git
   cd cloud-monitoring-dashboard
   ```
3. **Add upstream remote**:
   ```bash
   git remote add upstream https://github.com/original/cloud-monitoring-dashboard.git
   ```
4. **Create a branch** for your changes:
   ```bash
   git checkout -b feature/your-feature-name
   ```

## Development Setup

### Local Development

1. **Install dependencies**:
   ```bash
   pip install -r backend/requirements.txt
   ```

2. **Run services**:
   ```bash
   docker-compose up -d
   ```

3. **Run metrics API in dev mode**:
   ```bash
   cd backend
   uvicorn main:app --reload
   ```

### Environment Setup

Create a `.env` file:
```bash
cp .env.example .env
```

## How to Contribute

### Reporting Bugs

1. Check if the bug has already been reported in [Issues](https://github.com/username/repo/issues)
2. If not, create a new issue with:
   - Clear, descriptive title
   - Steps to reproduce
   - Expected vs actual behavior
   - Screenshots if applicable
   - Environment details (OS, Docker version, etc.)

### Suggesting Enhancements

1. Check if the enhancement has been suggested
2. Create a new issue with:
   - Clear description of the enhancement
   - Use cases and benefits
   - Possible implementation approach

### Submitting Changes

1. **Update your fork**:
   ```bash
   git fetch upstream
   git rebase upstream/main
   ```

2. **Make your changes**:
   - Write clean, readable code
   - Follow existing code style
   - Add comments for complex logic
   - Update documentation if needed

3. **Test your changes**:
   ```bash
   # Run the service
   docker-compose up -d --build

   # Test endpoints
   curl http://localhost:8000/health
   ```

4. **Commit your changes**:
   ```bash
   git add .
   git commit -m "Add feature: description"
   ```

   Use clear commit messages:
   - `feat: add new dashboard for network metrics`
   - `fix: resolve prometheus scraping issue`
   - `docs: update setup guide with troubleshooting`
   - `refactor: improve alert notification logic`

5. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```

6. **Create a Pull Request**

## Coding Standards

### Python (Backend)

- Follow [PEP 8](https://pep8.org/) style guide
- Use meaningful variable names
- Add docstrings to functions and classes
- Maximum line length: 100 characters

Example:
```python
def collect_metrics(interval: int = 60) -> Dict[str, float]:
    """
    Collect system metrics at specified interval.

    Args:
        interval: Collection interval in seconds

    Returns:
        Dictionary of metric names to values
    """
    pass
```

### Prometheus Queries

- Use clear, descriptive names for metrics
- Add comments explaining complex queries
- Follow Prometheus naming conventions

Example:
```yaml
# Alert when API error rate exceeds 5%
- alert: HighAPIErrorRate
  expr: rate(api_errors_total[5m]) / rate(api_requests_total[5m]) > 0.05
  for: 5m
```

### Grafana Dashboards

- Use consistent color schemes
- Add descriptions to panels
- Group related metrics
- Use variables for flexibility

### Terraform

- Use meaningful resource names
- Add comments for complex logic
- Use variables for configurable values
- Follow naming convention: `{project}-{resource}-{environment}`

## Testing

### Manual Testing

1. **Start services**:
   ```bash
   docker-compose up -d
   ```

2. **Test metrics collection**:
   ```bash
   curl http://localhost:8000/metrics
   ```

3. **Test alerts**:
   ```bash
   curl http://localhost:8000/simulate/alert
   ```

4. **Verify in Grafana**:
   - Open http://localhost:3000
   - Check dashboards display correctly

### Testing Checklist

Before submitting PR:
- [ ] All services start successfully
- [ ] Metrics are being collected
- [ ] Dashboards display correctly
- [ ] Alerts can be triggered
- [ ] No errors in logs
- [ ] Documentation is updated
- [ ] Code follows style guidelines

## Pull Request Process

1. **Ensure your PR**:
   - Addresses a single concern
   - Has a clear, descriptive title
   - Includes a description of changes
   - References related issues
   - Passes all tests

2. **PR Template**:
   ```markdown
   ## Description
   Brief description of changes

   ## Type of Change
   - [ ] Bug fix
   - [ ] New feature
   - [ ] Documentation update
   - [ ] Refactoring

   ## Testing
   Describe testing performed

   ## Checklist
   - [ ] Code follows style guidelines
   - [ ] Documentation updated
   - [ ] Tests pass
   - [ ] No breaking changes
   ```

3. **Review Process**:
   - Maintainers will review your PR
   - Address any feedback
   - Once approved, PR will be merged

## Areas for Contribution

We especially welcome contributions in:

- **New Metrics**: Additional system or application metrics
- **Dashboards**: New visualization dashboards
- **Alerts**: More sophisticated alerting rules
- **Documentation**: Tutorials, guides, examples
- **Bug Fixes**: Issues from GitHub Issues
- **Testing**: Unit tests, integration tests
- **Performance**: Optimization improvements

## Project Structure

```
cloud-monitoring-dashboard/
├── backend/              # FastAPI application
│   ├── main.py          # Main application
│   ├── alerting.py      # Alert handling
│   └── ...
├── grafana/             # Grafana configuration
│   ├── provisioning/    # Auto-provisioning
│   └── dashboards/      # Dashboard JSON files
├── prometheus/          # Prometheus configuration
│   ├── prometheus.yml   # Main config
│   ├── alert.rules.yml  # Alert rules
│   └── ...
├── terraform/           # AWS infrastructure
└── ...
```

## Questions?

- Open a GitHub issue
- Tag maintainers in PR comments
- Check existing documentation

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing! 🎉
