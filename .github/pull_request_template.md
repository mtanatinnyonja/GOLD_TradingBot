name: 🚀 Pull Request
description: Submit a pull request to improve the GOLD Trading Bot
title: "[PR] "
labels: ["pull request"]

body:
  - type: markdown
    attributes:
      value: |
        Thank you for contributing to the GOLD Trading Bot! 🎉
        Please fill out this template to help us review your changes.

  - type: dropdown
    id: pr-type
    attributes:
      label: Type of Change
      description: What type of change does this PR introduce?
      options:
        - 🐛 Bug fix (non-breaking change that fixes an issue)
        - ✨ New feature (non-breaking change that adds functionality)
        - 💥 Breaking change (fix or feature that causes existing functionality to not work)
        - 📚 Documentation update
        - 🧪 Test improvements
        - ♻️ Code refactoring
        - ⚡ Performance improvements
        - 🔧 Build/CI changes
      default: 0
    validations:
      required: true

  - type: textarea
    id: description
    attributes:
      label: Description
      description: Provide a clear and concise description of your changes
      placeholder: Describe what this PR does...
    validations:
      required: true

  - type: textarea
    id: motivation
    attributes:
      label: Motivation and Context
      description: Why is this change required? What problem does it solve?
      placeholder: Explain the motivation behind this change...

  - type: textarea
    id: testing
    attributes:
      label: Testing
      description: How has this been tested? Please describe your testing process.
      placeholder: |
        - [ ] Unit tests pass
        - [ ] Integration tests pass
        - [ ] Manual testing completed
        - [ ] Backtesting results verified
        - [ ] Demo trading tested

  - type: dropdown
    id: components
    attributes:
      label: Components Modified
      description: Which components does this PR affect?
      multiple: true
      options:
        - 🤖 Core Trading Bot
        - 📊 Machine Learning Model
        - 💰 Risk Management
        - 📈 Technical Indicators
        - 📰 News Detection
        - 🔌 MT5 Connector
        - 📋 Backtesting Engine
        - ⚙️ Configuration System
        - 🖥️ User Scripts
        - 📚 Documentation
        - 🧪 Tests
        - 📦 Build/Deploy

  - type: textarea
    id: breaking-changes
    attributes:
      label: Breaking Changes
      description: If this is a breaking change, describe what users need to do to adapt
      placeholder: Describe any breaking changes and migration steps...

  - type: textarea
    id: performance
    attributes:
      label: Performance Impact
      description: How does this change affect performance?
      placeholder: |
        - Trading latency: No impact/Improved/Degraded
        - Memory usage: No impact/Improved/Degraded  
        - CPU usage: No impact/Improved/Degraded
        - Backtesting speed: No impact/Improved/Degraded

  - type: checkboxes
    id: checklist
    attributes:
      label: Checklist
      description: Please confirm the following
      options:
        - label: My code follows the project's style guidelines
          required: true
        - label: I have performed a self-review of my code
          required: true
        - label: I have commented my code, particularly in hard-to-understand areas
          required: true
        - label: I have made corresponding changes to the documentation
          required: false
        - label: My changes generate no new warnings
          required: true
        - label: I have added tests that prove my fix is effective or that my feature works
          required: false
        - label: New and existing unit tests pass locally with my changes
          required: true
        - label: Any dependent changes have been merged and published
          required: true

  - type: textarea
    id: additional-context
    attributes:
      label: Additional Context
      description: Add any other context about the PR here
      placeholder: Screenshots, links to issues, related PRs, etc.