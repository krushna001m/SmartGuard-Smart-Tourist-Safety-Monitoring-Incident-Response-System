// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract MedicalRecords {
    struct Record {
        address owner;
        string dataHash;
        uint256 timestamp;
    }

    mapping(bytes32 => Record) public records;

    function storeRecord(bytes32 id, string memory dataHash) public {
        records[id] = Record(msg.sender, dataHash, block.timestamp);
    }

    function getRecord(bytes32 id) public view returns (address, string memory, uint256) {
        Record memory r = records[id];
        return (r.owner, r.dataHash, r.timestamp);
    }
}
