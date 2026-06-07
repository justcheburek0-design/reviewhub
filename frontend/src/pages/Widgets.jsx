import React, { useState } from 'react';
import { Plus, Code, Copy, Trash2, Settings, Eye, Globe, Check } from 'lucide-react';
import Card, { CardHeader, CardTitle, CardContent } from '../components/ui/Card';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';
import Modal from '../components/ui/Modal';
import Input from '../components/ui/Input';
import Textarea from '../components/ui/Textarea';
import Select from '../components/ui/Select';
import EmptyState from '../components/ui/EmptyState';
import Spinner from '../components/ui/Spinner';
import api from '../services/api';

export default function Widgets() {
  const [widgets, setWidgets] = useState([
    { id: 1, name: 'Homepage Widget', type: 'inline', status: 'active', reviews_count: 45, created_at: '2024-01-15' },
    { id: 2, name: 'Sidebar Carousel', type: 'carousel', status: 'active', reviews_count: 32, created_at: '2024-02-01' },
  ]);
  const [showCreate, setShowCreate] = useState(false);
  const [showEmbed, setShowEmbed] = useState(false);
  const [selectedWidget, setSelectedWidget] = useState(null);
  const [copied, setCopied] = useState(false);

  const [newWidget, setNewWidget] = useState({
    name: '', type: 'inline', max_reviews: 10, min_rating: 1, show_avatar: true,
    show_date: true, theme: 'light', accent_color: '#6366f1',
  });

  const handleCreate = async () => {
    try {
      const res = await api.post('/widgets', newWidget);
      setWidgets([...widgets, res.data]);
      setShowCreate(false);
    } catch { /* noop */ }
  };

  const handleDelete = async (id) => {
    if (confirm('Delete this widget?')) {
      await api.delete(`/widgets/${id}`);
      setWidgets(widgets.filter((w) => w.id !== id));
    }
  };

  const copyEmbedCode = (id) => {
    const code = `<script src="https://widget.reviewhub.io/rh.js"></script>
<div class="reviewhub-widget" data-widget-id="${id}"></div>`;
    navigator.clipboard.writeText(code);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const typeOptions = [
    { value: 'inline', label: 'Inline List' },
    { value: 'carousel', label: 'Carousel' },
    { value: 'grid', label: 'Grid' },
    { value: 'badge', label: 'Badge Only' },
  ];

  const themeOptions = [
    { value: 'light', label: 'Light' },
    { value: 'dark', label: 'Dark' },
    { value: 'auto', label: 'Auto' },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Widgets</h1>
          <p className="text-gray-500 mt-1">Embed review widgets on your website</p>
        </div>
        <Button onClick={() => setShowCreate(true)}>
          <Plus className="w-4 h-4" /> New Widget
        </Button>
      </div>

      {widgets.length === 0 ? (
        <EmptyState
          icon={Globe}
          title="No widgets yet"
          description="Create your first widget to start displaying reviews on your website."
          action={<Button onClick={() => setShowCreate(true)}>Create Widget</Button>}
        />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {widgets.map((widget) => (
            <Card key={widget.id}>
              <CardHeader>
                <div className="flex items-center justify-between">
                  <CardTitle>{widget.name}</CardTitle>
                  <Badge variant={widget.status === 'active' ? 'success' : 'default'}>
                    {widget.status}
                  </Badge>
                </div>
              </CardHeader>
              <CardContent>
                <div className="space-y-2 text-sm text-gray-600">
                  <p>Type: <span className="font-medium">{widget.type}</span></p>
                  <p>Reviews: <span className="font-medium">{widget.reviews_count}</span></p>
                  <p>Created: <span className="font-medium">{widget.created_at}</span></p>
                </div>
                <div className="flex items-center gap-2 mt-4">
                  <Button variant="secondary" size="sm" onClick={() => { setSelectedWidget(widget); setShowEmbed(true); }}>
                    <Code className="w-3.5 h-3.5" /> Embed
                  </Button>
                  <Button variant="ghost" size="sm">
                    <Settings className="w-3.5 h-3.5" />
                  </Button>
                  <Button variant="ghost" size="sm" onClick={() => handleDelete(widget.id)}>
                    <Trash2 className="w-3.5 h-3.5 text-red-500" />
                  </Button>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      <Modal isOpen={showCreate} onClose={() => setShowCreate(false)} title="Create Widget" size="lg">
        <div className="space-y-4">
          <Input label="Widget Name" value={newWidget.name}
            onChange={(e) => setNewWidget({ ...newWidget, name: e.target.value })}
            placeholder="e.g., Homepage Reviews" />
          <div className="grid grid-cols-2 gap-4">
            <Select label="Type" options={typeOptions} value={newWidget.type}
              onChange={(e) => setNewWidget({ ...newWidget, type: e.target.value })} />
            <Select label="Theme" options={themeOptions} value={newWidget.theme}
              onChange={(e) => setNewWidget({ ...newWidget, theme: e.target.value })} />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <Input label="Max Reviews" type="number" value={newWidget.max_reviews}
              onChange={(e) => setNewWidget({ ...newWidget, max_reviews: parseInt(e.target.value) })} />
            <Input label="Min Rating Filter" type="number" min={1} max={5} value={newWidget.min_rating}
              onChange={(e) => setNewWidget({ ...newWidget, min_rating: parseInt(e.target.value) })} />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Accent Color</label>
            <input type="color" value={newWidget.accent_color}
              onChange={(e) => setNewWidget({ ...newWidget, accent_color: e.target.value })}
              className="w-full h-10 rounded-lg border border-gray-200 cursor-pointer" />
          </div>
          <div className="flex items-center gap-4">
            <label className="flex items-center gap-2">
              <input type="checkbox" checked={newWidget.show_avatar}
                onChange={(e) => setNewWidget({ ...newWidget, show_avatar: e.target.checked })}
                className="rounded border-gray-300 text-indigo-600" />
              <span className="text-sm">Show avatars</span>
            </label>
            <label className="flex items-center gap-2">
              <input type="checkbox" checked={newWidget.show_date}
                onChange={(e) => setNewWidget({ ...newWidget, show_date: e.target.checked })}
                className="rounded border-gray-300 text-indigo-600" />
              <span className="text-sm">Show dates</span>
            </label>
          </div>
          <div className="flex justify-end gap-2">
            <Button variant="secondary" onClick={() => setShowCreate(false)}>Cancel</Button>
            <Button onClick={handleCreate}>Create Widget</Button>
          </div>
        </div>
      </Modal>

      <Modal isOpen={showEmbed} onClose={() => setShowEmbed(false)} title="Embed Code">
        {selectedWidget && (
          <div className="space-y-4">
            <p className="text-sm text-gray-600">Copy and paste this code into your website HTML:</p>
            <div className="relative">
              <pre className="bg-gray-900 text-green-400 p-4 rounded-lg text-sm overflow-x-auto">
{`<script src="https://widget.reviewhub.io/rh.js"></script>
<div class="reviewhub-widget" data-widget-id="${selectedWidget.id}"></div>`}
              </pre>
              <button
                onClick={() => copyEmbedCode(selectedWidget.id)}
                className="absolute top-2 right-2 p-2 bg-gray-800 rounded-lg hover:bg-gray-700 transition-colors"
              >
                {copied ? <Check className="w-4 h-4 text-green-400" /> : <Copy className="w-4 h-4 text-gray-400" />}
              </button>
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
}
