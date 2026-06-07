import React, { useState } from 'react';
import { Plus, Webhook, Trash2, CheckCircle, XCircle, Settings, ExternalLink } from 'lucide-react';
import Card, { CardHeader, CardTitle, CardContent } from '../components/ui/Card';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';
import Modal from '../components/ui/Modal';
import Input from '../components/ui/Input';
import Select from '../components/ui/Select';
import EmptyState from '../components/ui/EmptyState';

const integrationsList = [
  { id: 1, name: 'Slack Notifications', type: 'slack', status: 'active', last_triggered: '2024-03-15 14:30' },
  { id: 2, name: 'Zapier Webhook', type: 'webhook', status: 'active', last_triggered: '2024-03-15 12:00' },
  { id: 3, name: 'Shopify Sync', type: 'shopify', status: 'error', last_triggered: '2024-03-10 09:15' },
];

export default function Integrations() {
  const [integrations, setIntegrations] = useState(integrationsList);
  const [showCreate, setShowCreate] = useState(false);
  const [newIntegration, setNewIntegration] = useState({ name: '', type: 'webhook', url: '', events: [] });

  const typeOptions = [
    { value: 'webhook', label: 'Webhook' },
    { value: 'slack', label: 'Slack' },
    { value: 'zapier', label: 'Zapier' },
    { value: 'shopify', label: 'Shopify' },
    { value: 'woocommerce', label: 'WooCommerce' },
  ];

  const eventsList = [
    'review.created', 'review.updated', 'review.deleted',
    'review.replied', 'widget.viewed',
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Integrations</h1>
          <p className="text-gray-500 mt-1">Connect ReviewHub with your favorite tools</p>
        </div>
        <Button variant="secondary" disabled>
          <ExternalLink className="w-4 h-4" /> Browse Marketplace
        </Button>
      </div>

      <Badge variant="primary">PRO FEATURE</Badge>

      {integrations.length === 0 ? (
        <EmptyState
          icon={Webhook}
          title="No integrations"
          description="Connect your review workflow with external tools."
          action={<Button onClick={() => setShowCreate(true)}>Add Integration</Button>}
        />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {integrations.map((integration) => (
            <Card key={integration.id}>
              <CardHeader>
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 bg-indigo-100 rounded-lg flex items-center justify-center">
                      <Webhook className="w-5 h-5 text-indigo-600" />
                    </div>
                    <div>
                      <CardTitle>{integration.name}</CardTitle>
                      <p className="text-xs text-gray-500">{integration.type}</p>
                    </div>
                  </div>
                  <Badge variant={integration.status === 'active' ? 'success' : 'danger'}>
                    {integration.status === 'active' ? (
                      <span className="flex items-center gap-1"><CheckCircle className="w-3 h-3" /> Active</span>
                    ) : (
                      <span className="flex items-center gap-1"><XCircle className="w-3 h-3" /> Error</span>
                    )}
                  </Badge>
                </div>
              </CardHeader>
              <CardContent>
                <p className="text-sm text-gray-500 mb-3">Last triggered: {integration.last_triggered}</p>
                <div className="flex items-center gap-2">
                  <Button variant="secondary" size="sm">
                    <Settings className="w-3.5 h-3.5" /> Configure
                  </Button>
                  <Button variant="ghost" size="sm" onClick={() => {
                    setIntegrations(integrations.filter((i) => i.id !== integration.id));
                  }}>
                    <Trash2 className="w-3.5 h-3.5 text-red-500" />
                  </Button>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      <Modal isOpen={showCreate} onClose={() => setShowCreate(false)} title="Add Integration" size="lg">
        <div className="space-y-4">
          <Input label="Integration Name" value={newIntegration.name}
            onChange={(e) => setNewIntegration({ ...newIntegration, name: e.target.value })} />
          <Select label="Type" options={typeOptions} value={newIntegration.type}
            onChange={(e) => setNewIntegration({ ...newIntegration, type: e.target.value })} />
          {newIntegration.type === 'webhook' && (
            <Input label="Webhook URL" value={newIntegration.url}
              onChange={(e) => setNewIntegration({ ...newIntegration, url: e.target.value })}
              placeholder="https://hooks.slack.com/..." />
          )}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Events</label>
            <div className="space-y-2">
              {eventsList.map((event) => (
                <label key={event} className="flex items-center gap-2">
                  <input type="checkbox" className="rounded border-gray-300 text-indigo-600" />
                  <span className="text-sm text-gray-600">{event}</span>
                </label>
              ))}
            </div>
          </div>
          <div className="flex justify-end gap-2">
            <Button variant="secondary" onClick={() => setShowCreate(false)}>Cancel</Button>
            <Button onClick={() => setShowCreate(false)}>Connect</Button>
          </div>
        </div>
      </Modal>
    </div>
  );
}
