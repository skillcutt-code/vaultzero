// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/**
 * @title VaultZeroDisperse
 * @notice Stateless atomic ETH and ERC-20 batch distributor with instant fee forwarding and excess-value refunds.
 * @dev Holds zero funds between transactions; compatible with non-standard ERC-20 tokens (e.g., USDT).
 */
contract VaultZeroDisperse {
    address public immutable feeCollector;
    uint256 public immutable protocolFeeWei;

    uint256 private locked = 1;

    error InsufficientFee();
    error InsufficientValue();
    error EmptyBatch();
    error LengthMismatch();
    error ZeroAddress();
    error ReentrancyGuard();
    error TransferFailed();

    event BatchDispersed(
        address indexed sender,
        address indexed token,
        uint256 recipientCount,
        uint256 totalSent,
        uint256 feePaid
    );

    modifier nonReentrant() {
        if (locked != 1) revert ReentrancyGuard();
        locked = 2;
        _;
        locked = 1;
    }

    constructor(address _feeCollector, uint256 _protocolFeeWei) {
        if (_feeCollector == address(0)) revert ZeroAddress();
        feeCollector = _feeCollector;
        protocolFeeWei = _protocolFeeWei;
    }

    receive() external payable {
        revert TransferFailed();
    }

    fallback() external payable {
        revert TransferFailed();
    }

    function disperseETH(
        address[] calldata recipients,
        uint256[] calldata values
    ) external payable nonReentrant {
        uint256 count = recipients.length;
        if (count == 0) revert EmptyBatch();
        if (count != values.length) revert LengthMismatch();

        uint256 totalSent = 0;
        for (uint256 i = 0; i < count; ++i) {
            if (recipients[i] == address(0)) revert ZeroAddress();
            totalSent += values[i];
        }

        uint256 requiredTotal = protocolFeeWei + totalSent;
        if (msg.value < requiredTotal) revert InsufficientValue();

        (bool feeOk, ) = feeCollector.call{value: protocolFeeWei}("");
        if (!feeOk) revert TransferFailed();

        for (uint256 i = 0; i < count; ++i) {
            (bool ok, ) = recipients[i].call{value: values[i]}("");
            if (!ok) revert TransferFailed();
        }

        uint256 excess = msg.value - requiredTotal;
        if (excess > 0) {
            (bool refundOk, ) = msg.sender.call{value: excess}("");
            if (!refundOk) revert TransferFailed();
        }

        emit BatchDispersed(msg.sender, address(0), count, totalSent, protocolFeeWei);
    }

    function disperseToken(
        address token,
        address[] calldata recipients,
        uint256[] calldata values
    ) external payable nonReentrant {
        if (token == address(0)) revert ZeroAddress();
        uint256 count = recipients.length;
        if (count == 0) revert EmptyBatch();
        if (count != values.length) revert LengthMismatch();
        if (msg.value < protocolFeeWei) revert InsufficientFee();

        if (protocolFeeWei > 0) {
            (bool feeOk, ) = feeCollector.call{value: protocolFeeWei}("");
            if (!feeOk) revert TransferFailed();
        }

        uint256 totalSent = 0;
        for (uint256 i = 0; i < count; ++i) {
            address recipient = recipients[i];
            if (recipient == address(0)) revert ZeroAddress();
            uint256 amount = values[i];
            totalSent += amount;

            // Safe low-level transferFrom supports both standard ERC-20 and non-returning tokens like USDT
            (bool success, bytes memory data) = token.call(
                abi.encodeWithSelector(0x23b872dd, msg.sender, recipient, amount)
            );
            if (!success || (data.length != 0 && !abi.decode(data, (bool)))) {
                revert TransferFailed();
            }
        }

        uint256 excess = msg.value - protocolFeeWei;
        if (excess > 0) {
            (bool refundOk, ) = msg.sender.call{value: excess}("");
            if (!refundOk) revert TransferFailed();
        }

        emit BatchDispersed(msg.sender, token, count, totalSent, protocolFeeWei);
    }
}
