@description('Globally unique storage account name, 3-24 lowercase letters/numbers.')
param storageAccountName string
@description('Azure region for resources.')
param location string = resourceGroup().location
@description('Globally unique Azure SQL logical server name.')
param sqlServerName string
@secure()
param sqlAdminPassword string
param sqlAdminLogin string = 'exchangeadmin'

resource storage 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: storageAccountName
  location: location
  sku: { name: 'Standard_LRS' }
  kind: 'StorageV2'
  properties: {
    isHnsEnabled: true
    minimumTlsVersion: 'TLS1_2'
    allowBlobPublicAccess: false
    supportsHttpsTrafficOnly: true
  }
}
resource filesystem 'Microsoft.Storage/storageAccounts/blobServices/containers@2023-05-01' = {
  name: '${storage.name}/default/market-data'
  properties: { publicAccess: 'None' }
}
resource sqlServer 'Microsoft.Sql/servers@2023-08-01-preview' = {
  name: sqlServerName
  location: location
  properties: {
    administratorLogin: sqlAdminLogin
    administratorLoginPassword: sqlAdminPassword
    version: '12.0'
    minimalTlsVersion: '1.2'
    publicNetworkAccess: 'Enabled'
  }
}
resource sqlDatabase 'Microsoft.Sql/servers/databases@2023-08-01-preview' = {
  name: '${sqlServer.name}/exchangepulse'
  location: location
  sku: { name: 'Basic', tier: 'Basic' }
  properties: { collation: 'SQL_Latin1_General_CP1_CI_AS', maxSizeBytes: 2147483648 }
}
output storageEndpoint string = storage.properties.primaryEndpoints.dfs
output sqlServerFqdn string = sqlServer.properties.fullyQualifiedDomainName
