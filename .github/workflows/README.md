# CI/CD Pipeline Documentation

## Overview

This directory contains GitHub Actions workflows for continuous integration and continuous deployment (CI/CD) of the Visa Assistant Bot project.

## Workflows

### `ci-cd.yml` - Main CI/CD Pipeline

Comprehensive pipeline that handles testing, building, and deployment.

#### Trigger Events
- **Push** to `main` or `develop` branches
- **Pull requests** to `main` or `develop` branches
- **Manual dispatch** via GitHub Actions UI

#### Jobs

##### 1. Test (`test`)
Runs automated tests with coverage reporting.

**Services:**
- PostgreSQL 16 (test database)
- Redis 7 (cache)

**Steps:**
- Checkout code
- Set up Python 3.12
- Install system dependencies (Tesseract OCR, Poppler)
- Install Python dependencies
- Install Playwright browsers
- Run database migrations
- Execute tests with coverage
- Upload coverage to Codecov

**Environment Variables Required:**
- `DATABASE_URL` - Auto-configured for tests
- `REDIS_URL` - Auto-configured for tests
- `TELEGRAM_BOT_TOKEN` - Test token
- `ENCRYPTION_KEY` - Auto-generated

##### 2. Lint (`lint`)
Checks code quality and formatting.

**Tools:**
- **Black** - Python code formatting
- **isort** - Import sorting
- **flake8** - Linting and style checking

**Note:** Linting failures don't block the pipeline (continue-on-error: true) but should be fixed.

##### 3. Build (`build`)
Builds and pushes Docker images to GitHub Container Registry.

**Conditions:**
- Only runs on push to `main` or `develop`
- Requires `test` and `lint` jobs to pass

**Services Built:**
- `telegram-bot` - Telegram bot service
- `scheduler` - Visa monitoring scheduler
- `evisa-api` - eVisa automation API

**Image Tags:**
- `latest` - Latest main branch build
- `<branch>` - Branch-specific tag
- `<branch>-<sha>` - Commit-specific tag

**Registry:** `ghcr.io/<owner>/<repo>/<service>`

##### 4. Security (`security`)
Scans for vulnerabilities using Trivy.

**Scan Types:**
- Filesystem vulnerabilities
- Dependency vulnerabilities
- Configuration issues

**Results:** Uploaded to GitHub Security tab

##### 5. Deploy (`deploy`)
Deploys to staging or production environment.

**Conditions:**
- Manual trigger via `workflow_dispatch`, OR
- Automatic on push to `main`

**Deployment Method:** SSH to VPS

**Steps:**
1. SSH to deployment server
2. Pull latest code
3. Pull Docker images from registry
4. Restart services with docker-compose
5. Run database migrations
6. Clean up unused Docker resources

##### 6. Notify (`notify`)
Sends notifications on pipeline failure.

**Triggers:** Runs only if any previous job fails

## Configuration

### Required GitHub Secrets

Add these secrets in **Settings → Secrets and variables → Actions**:

#### Deployment Secrets
```
DEPLOY_HOST         - VPS hostname or IP address
DEPLOY_USER         - SSH username
DEPLOY_SSH_KEY      - SSH private key for authentication
DEPLOY_PORT         - SSH port (default: 22)
DEPLOY_PATH         - Path to project directory on VPS
```

#### Optional Secrets
```
CODECOV_TOKEN       - Codecov API token (for private repos)
TELEGRAM_WEBHOOK    - Telegram webhook for notifications
SLACK_WEBHOOK       - Slack webhook for notifications
```

### Environment Configuration

#### Staging Environment
- Name: `staging`
- Branch: `develop`
- URL: Configure in Settings → Environments

#### Production Environment
- Name: `production`
- Branch: `main`
- URL: Configure in Settings → Environments
- **Recommended:** Enable required reviewers for production deployments

## Usage

### Running Tests Locally

```bash
# Install test dependencies
pip install pytest pytest-asyncio pytest-cov

# Run all tests
pytest

# Run specific test file
pytest tests/test_database.py

# Run with coverage
pytest --cov=. --cov-report=html

# Run only unit tests
pytest -m unit

# Run excluding slow tests
pytest -m "not slow"
```

### Running Linters Locally

```bash
# Install linting tools
pip install black isort flake8

# Format code
black .
isort .

# Check formatting (without making changes)
black --check .
isort --check-only .

# Run linter
flake8 .
```

### Building Docker Images Locally

```bash
# Build all services
docker-compose build

# Build specific service
docker-compose build telegram-bot

# Build and run
docker-compose up -d --build
```

### Manual Deployment

```bash
# Trigger manual deployment via GitHub CLI
gh workflow run ci-cd.yml

# Or use the GitHub Actions UI:
# Actions → CI/CD Pipeline → Run workflow → Select branch
```

## Pipeline Status

Add status badges to your README.md:

```markdown
[![CI/CD Pipeline](https://github.com/<owner>/<repo>/actions/workflows/ci-cd.yml/badge.svg)](https://github.com/<owner>/<repo>/actions/workflows/ci-cd.yml)
[![codecov](https://codecov.io/gh/<owner>/<repo>/branch/main/graph/badge.svg)](https://codecov.io/gh/<owner>/<repo>)
```

## Monitoring

### GitHub Actions Dashboard
View pipeline runs: **Actions** tab in GitHub repository

### Logs
- Click on any workflow run to view detailed logs
- Each job has separate logs
- Failed steps are highlighted in red

### Notifications
- GitHub automatically notifies on pipeline failures
- Configure email notifications in **Settings → Notifications**
- Add custom notifications in the `notify` job

## Troubleshooting

### Test Failures

**Issue:** Tests fail with database connection errors
**Solution:** Check PostgreSQL service health in workflow logs

**Issue:** Playwright tests fail
**Solution:** Ensure `playwright install chromium` runs successfully

### Build Failures

**Issue:** Docker build fails with "context deadline exceeded"
**Solution:** Increase build timeout or optimize Dockerfile

**Issue:** Permission denied pushing to registry
**Solution:** Check `GITHUB_TOKEN` permissions in workflow

### Deployment Failures

**Issue:** SSH connection timeout
**Solution:**
- Verify `DEPLOY_HOST` and `DEPLOY_PORT` secrets
- Check VPS firewall rules (allow GitHub Actions IPs if needed)

**Issue:** Docker-compose command not found
**Solution:** Install Docker and docker-compose on VPS

**Issue:** Permission denied on VPS
**Solution:**
- Verify `DEPLOY_USER` has sudo permissions
- Add user to docker group: `sudo usermod -aG docker $USER`

### Coverage Issues

**Issue:** Coverage report not uploaded
**Solution:** Check `CODECOV_TOKEN` if using private repository

## Best Practices

1. **Branch Protection**
   - Require CI/CD pipeline to pass before merging
   - Enable in **Settings → Branches → Branch protection rules**

2. **Code Review**
   - Require at least 1 approval for production deployments
   - Use pull request templates

3. **Testing**
   - Maintain >60% test coverage (target 80% for critical paths)
   - Write tests for new features before merging

4. **Security**
   - Never commit secrets to repository
   - Rotate secrets regularly
   - Review Trivy scan results

5. **Deployment**
   - Test in staging before deploying to production
   - Use manual approval for production deployments
   - Monitor logs after deployment

6. **Performance**
   - Pipeline should complete in <5 minutes for MVP
   - Use caching for dependencies
   - Parallelize independent jobs

## Future Enhancements

- [ ] Add automated rollback on deployment failure
- [ ] Implement canary deployments
- [ ] Add performance benchmarking tests
- [ ] Integrate Sentry for error tracking
- [ ] Add Slack/Telegram notifications
- [ ] Implement blue-green deployments
- [ ] Add load testing workflow
- [ ] Automated changelog generation
- [ ] Dependency update automation (Dependabot)
- [ ] Multi-region deployment support

## Resources

- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [Docker Build Action](https://github.com/docker/build-push-action)
- [Pytest Documentation](https://docs.pytest.org/)
- [Codecov Documentation](https://docs.codecov.com/)
- [Trivy Security Scanner](https://github.com/aquasecurity/trivy)

---

**Last Updated:** 2026-01-26
**Maintained By:** Claude Agent
