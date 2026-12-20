import {defineConfig} from '@playwright/test'
export default defineConfig({
 testDir:'./browser', timeout:45000, reporter:'list', use:{
  baseURL:'http://127.0.0.1:'+process.env.FORMA_PORT,launchOptions:{executablePath:process.env.FORMA_CHROME},
  trace:'off', screenshot:'off'
 },
 outputDir:process.env.FORMA_HOME+'/results'
})
