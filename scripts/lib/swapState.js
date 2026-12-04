// Decoding and labelling of on-chain swap records.
const { ethers } = require("ethers");

const core = require("../../web/htlc-core").create(ethers);

module.exports = {
  STATE_NAMES: core.STATE_NAMES,
  classify: core.classify,
  decodeSwap: core.decodeSwap,
  equalBytes32: core.equalBytes32,
  isSameAddress: core.isSameAddress,
};


