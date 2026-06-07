import React, { useState } from 'react';
import { Building, Users, Key, Bell, Shield, Trash2, Plus } from 'lucide-react';
import Card, { CardHeader, CardTitle, CardContent } from '../components/ui/Card';
import Button from '../components/ui/Button';
import Input from '../components/ui/Input';
import Textarea from '../components/ui/Textarea';
import Badge from '../components/ui/Badge';
import Modal from '../components/ui/Modal';

const membersList = [
  { id: 1, name: 'John Doe', email: 'john@company.com', role: 'owner', joined: '2024-01-01' },
  { id: 2, name: 'Jane Smith', email: 'jane@company.com', role: 'admin', joined: '2024-01-15' },
  { id: 3, name: 'Bob Wilson', email: 'bob@company.com', role: 'member', joined: '2024-02-01' },
];

export default function Settings() {
  const [activeTab, setActiveTab] = useState('organization');
  const [showInvite, setShowInvite] = useState(false);
  const [showChangePassword, setShowChangePassword] = useState(false);
  const [inviteEmail, setInviteEmail] = useState('');
  const [inviteRole, setInviteRole] = useState('member');
  const [orgData, setOrgData] = useState({
    name: 'Acme Corp',
    website: 'https://acme.com',
    industry: 'Technology',
    description: 'A leading technology company',
  });

  const tabs = [
    { id: 'organization', label: 'Organization', icon: Building },
    { id: 'members', label: 'Members', icon: Users },
    { id: 'api-keys', label: 'API Keys', icon: Key },
    { id: 'notifications', label: 'Notifications', icon: Bell },
    { id: 'security', label: 'Security', icon: Shield },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Settings</h1>
        <p className="text-gray-500 mt-1">Manage your organization and account</p>
      </div>

      <div className="flex gap-6">
        <div className="w-56 flex-shrink-0">
          <nav className="space-y-1">
            {tabs.map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors ${
                  activeTab === tab.id
                    ? 'bg-indigo-50 text-indigo-600 font-medium'
                    : 'text-gray-600 hover:bg-gray-50'
                }`}
              >
                <tab.icon className="w-4 h-4" />
                {tab.label}
              </button>
            ))}
          </nav>
        </div>

        <div className="flex-1">
          {activeTab === 'organization' && (
            <Card>
              <CardHeader><CardTitle>Organization Details</CardTitle></CardHeader>
              <CardContent>
                <div className="space-y-4 max-w-lg">
                  <Input label="Organization Name" value={orgData.name}
                    onChange={(e) => setOrgData({ ...orgData, name: e.target.value })} />
                  <Input label="Website" value={orgData.website}
                    onChange={(e) => setOrgData({ ...orgData, website: e.target.value })} />
                  <Input label="Industry" value={orgData.industry}
                    onChange={(e) => setOrgData({ ...orgData, industry: e.target.value })} />
                  <Textarea label="Description" value={orgData.description} rows={3}
                    onChange={(e) => setOrgData({ ...orgData, description: e.target.value })} />
                  <Button>Save Changes</Button>
                </div>
              </CardContent>
            </Card>
          )}

          {activeTab === 'members' && (
            <Card>
              <CardHeader>
                <div className="flex items-center justify-between">
                  <CardTitle>Team Members</CardTitle>
                  <Button size="sm" onClick={() => setShowInvite(true)}>
                    <Plus className="w-4 h-4" /> Invite
                  </Button>
                </div>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {membersList.map((member) => (
                    <div key={member.id} className="flex items-center justify-between p-3 rounded-lg hover:bg-gray-50">
                      <div className="flex items-center gap-3">
                        <div className="w-10 h-10 bg-indigo-100 rounded-full flex items-center justify-center">
                          <span className="text-sm font-medium text-indigo-600">{member.name.charAt(0)}</span>
                        </div>
                        <div>
                          <p className="font-medium text-gray-900">{member.name}</p>
                          <p className="text-sm text-gray-500">{member.email}</p>
                        </div>
                      </div>
                      <div className="flex items-center gap-3">
                        <Badge variant={member.role === 'owner' ? 'primary' : 'default'}>{member.role}</Badge>
                        {member.role !== 'owner' && (
                          <button className="p-1.5 rounded-lg hover:bg-red-50">
                            <Trash2 className="w-4 h-4 text-red-500" />
                          </button>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          )}

          {activeTab === 'api-keys' && (
            <Card>
              <CardHeader><CardTitle>API Keys</CardTitle></CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="p-4 bg-gray-50 rounded-lg">
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-medium text-gray-700">Production Key</span>
                      <Badge variant="success">Active</Badge>
                    </div>
                    <code className="text-sm text-gray-600 font-mono">rh_live_****************************</code>
                  </div>
                  <div className="p-4 bg-gray-50 rounded-lg">
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-medium text-gray-700">Test Key</span>
                      <Badge variant="success">Active</Badge>
                    </div>
                    <code className="text-sm text-gray-600 font-mono">rh_test_****************************</code>
                  </div>
                  <Button variant="secondary">Generate New Key</Button>
                </div>
              </CardContent>
            </Card>
          )}

          {activeTab === 'notifications' && (
            <Card>
              <CardHeader><CardTitle>Notification Preferences</CardTitle></CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {[
                    { label: 'New review received', desc: 'Get notified when a new review is submitted', default: true },
                    { label: 'Negative review alert', desc: 'Alert for reviews with 2 stars or less', default: true },
                    { label: 'Weekly digest', desc: 'Weekly summary of review activity', default: false },
                    { label: 'Monthly report', desc: 'Monthly analytics report', default: true },
                    { label: 'Integration errors', desc: 'Alert when an integration fails', default: true },
                  ].map((item) => (
                    <div key={item.label} className="flex items-center justify-between p-3 rounded-lg hover:bg-gray-50">
                      <div>
                        <p className="font-medium text-gray-900">{item.label}</p>
                        <p className="text-sm text-gray-500">{item.desc}</p>
                      </div>
                      <label className="relative inline-flex items-center cursor-pointer">
                        <input type="checkbox" defaultChecked={item.default} className="sr-only peer" />
                        <div className="w-11 h-6 bg-gray-200 peer-focus:ring-2 peer-focus:ring-indigo-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-indigo-600" />
                      </label>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          )}

          {activeTab === 'security' && (
            <Card>
              <CardHeader><CardTitle>Security Settings</CardTitle></CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                    <div>
                      <p className="font-medium text-gray-900">Change Password</p>
                      <p className="text-sm text-gray-500">Last changed 30 days ago</p>
                    </div>
                    <Button variant="secondary" size="sm" onClick={() => setShowChangePassword(true)}>Change</Button>
                  </div>
                  <div className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                    <div>
                      <p className="font-medium text-gray-900">Two-Factor Authentication</p>
                      <p className="text-sm text-gray-500">Add an extra layer of security</p>
                    </div>
                    <Button variant="secondary" size="sm">Enable</Button>
                  </div>
                  <div className="flex items-center justify-between p-4 bg-red-50 rounded-lg">
                    <div>
                      <p className="font-medium text-red-900">Delete Organization</p>
                      <p className="text-sm text-red-600">Permanently delete your organization and all data</p>
                    </div>
                    <Button variant="danger" size="sm">Delete</Button>
                  </div>
                </div>
              </CardContent>
            </Card>
          )}
        </div>
      </div>

      <Modal isOpen={showInvite} onClose={() => setShowInvite(false)} title="Invite Team Member">
        <div className="space-y-4">
          <Input label="Email Address" type="email" value={inviteEmail}
            onChange={(e) => setInviteEmail(e.target.value)} placeholder="colleague@company.com" />
          <div className="space-y-1.5">
            <label className="block text-sm font-medium text-gray-700">Role</label>
            <select value={inviteRole} onChange={(e) => setInviteRole(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg text-sm">
              <option value="admin">Admin</option>
              <option value="member">Member</option>
              <option value="viewer">Viewer</option>
            </select>
          </div>
          <div className="flex justify-end gap-2">
            <Button variant="secondary" onClick={() => setShowInvite(false)}>Cancel</Button>
            <Button onClick={() => setShowInvite(false)}>Send Invite</Button>
          </div>
        </div>
      </Modal>

      <Modal isOpen={showChangePassword} onClose={() => setShowChangePassword(false)} title="Change Password">
        <div className="space-y-4">
          <Input label="Current Password" type="password" />
          <Input label="New Password" type="password" />
          <Input label="Confirm New Password" type="password" />
          <div className="flex justify-end gap-2">
            <Button variant="secondary" onClick={() => setShowChangePassword(false)}>Cancel</Button>
            <Button onClick={() => setShowChangePassword(false)}>Update Password</Button>
          </div>
        </div>
      </Modal>
    </div>
  );
}
