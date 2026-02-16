// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title RewardDistributor
 * @dev WARNING: This is a demonstration stub for project extraction.
 * It is NOT AUDITED and LACKS PRODUCTION SECURITY FEATURES.
 * In a real environment, use OpenZeppelin AccessControl and ReentrancyGuard.
 */
interface IERC20 {
    function transfer(address to, uint256 amount) external returns (bool);
    function transferFrom(address from, address to, uint256 amount) external returns (bool);
}

contract RewardDistributor {
    IERC20 public immutable token;
    address public oracle;
    address public admin;

    mapping(address => uint256) public pendingRewards;
    uint256 public totalPending;

    event RewardAdded(address indexed user, uint256 amount);
    event RewardClaimed(address indexed user, uint256 amount);

    modifier onlyOracle() {
        require(msg.sender == oracle, "Only oracle");
        _;
    }

    modifier onlyAdmin() {
        require(msg.sender == admin, "Only admin");
        _;
    }

    constructor(address _token, address _oracle) {
        token = IERC20(_token);
        oracle = _oracle;
        admin = msg.sender;
    }

    function setOracle(address _oracle) external onlyAdmin {
        oracle = _oracle;
    }

    function addReward(address user, uint256 amount) external onlyOracle {
        require(amount > 0, "Amount must be positive");
        pendingRewards[user] += amount;
        totalPending += amount;
        emit RewardAdded(user, amount);
    }

    function claim() external {
        uint256 reward = pendingRewards[msg.sender];
        require(reward > 0, "No pending reward");

        // Potential reentrancy vulnerability here in this stub implementation!
        pendingRewards[msg.sender] = 0;
        totalPending -= reward;
        require(token.transfer(msg.sender, reward), "Transfer failed");
        emit RewardClaimed(msg.sender, reward);
    }

    function fundContract(uint256 amount) external onlyAdmin {
        require(token.transferFrom(msg.sender, address(this), amount), "Transfer failed");
    }
}
