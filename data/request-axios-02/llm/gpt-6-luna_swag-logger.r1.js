const axios = require('axios');

module.exports = {
  defaultConfig: {
    enabled: true,
  },
  pluginName: 'SwagLogger',
  pluginDescription: 'Transfers your Guild War data to gw.swop.one automatically.',
  log_url: 'https://gw.swop.one/data/upload/',
  init(proxy, config) {
    proxy.on('GetGuildWarBattleLogByGuildId', (req, resp) => {
      if (config.Config.Plugins[this.pluginName].enabled) {
        this.log(proxy, req, resp);
      }
    });
    proxy.on('GetGuildWarBattleLogByWizardId', (req, resp) => {
      if (config.Config.Plugins[this.pluginName].enabled) {
        this.log(proxy, req, resp);
      }
    });
  },

  log(proxy, req, resp) {
    const { command } = req;

    axios.post(this.log_url, resp)
      .then((response) => {
        if (response.status === 200) {
          proxy.log({ type: 'success', source: 'plugin', name: this.pluginName, message: `${command} logged successfully` });
        } else {
          proxy.log({
            type: 'error',
            source: 'plugin',
            name: this.pluginName,
            message: `Request failed: Server responded with code: ${response.status}`,
          });
        }
      })
      .catch((error) => {
        if (error.response) {
          proxy.log({
            type: 'error',
            source: 'plugin',
            name: this.pluginName,
            message: `Request failed: Server responded with code: ${error.response.status}`,
          });
        } else {
          proxy.log({ type: 'error', source: 'plugin', name: this.pluginName, message: `Error: ${error.message}` });
        }
      });
  },
};
