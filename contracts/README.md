# CREAI Smart Contracts

This directory contains the core smart contracts for the CREAI platform.

## Contracts
- **CREAIToken.sol:** An ERC-20 compatible token for the platform economy.
- **RewardDistributor.sol:** Handles the distribution of rewards from the treasury to users based on creative contributions.

## Current Status
The contracts provided here are **demonstration stubs**. They implement the core logic discussed in the project vision but lack production-grade security features, such as:
- Formal verification.
- Reentrancy guards.
- Comprehensive access control (currently using simple owner/admin checks).
- Full compatibility with OpenZeppelin (inheritance is commented out for portability in this extraction).

## Deployment
In a production environment, use a framework like Hardhat or Foundry and ensure you inherit from audited libraries like OpenZeppelin.
