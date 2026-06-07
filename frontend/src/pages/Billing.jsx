import React, { useState } from 'react';
import { Check, Sparkles, CreditCard, FileText, ExternalLink } from 'lucide-react';
import Card, { CardHeader, CardTitle, CardContent } from '../components/ui/Card';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';

const plans = [
  {
    id: 'free', name: 'Free', price: 0, period: 'forever',
    description: 'Perfect for getting started',
    features: ['Up to 50 reviews/month', '1 widget', 'Basic dashboard', 'Email support'],
    cta: 'Current Plan', current: true,
  },
  {
    id: 'starter', name: 'Starter', price: 19, period: 'month',
    description: 'For growing businesses',
    features: ['Up to 1,000 reviews/month', '3 widgets', 'Custom branding', 'Email & chat support'],
    cta: 'Upgrade', current: false,
  },
  {
    id: 'professional', name: 'Professional', price: 49, period: 'month',
    description: 'Most popular for teams',
    features: ['Up to 10,000 reviews/month', 'Unlimited widgets', 'AI sentiment analysis', 'Integrations', 'Priority support'],
    cta: 'Upgrade', current: false, popular: true,
  },
  {
    id: 'enterprise', name: 'Enterprise', price: 199, period: 'month',
    description: 'For large organizations',
    features: ['Unlimited reviews', 'Unlimited everything', 'Custom integrations', 'Dedicated account manager', 'SLA guarantee'],
    cta: 'Contact Sales', current: false,
  },
];

const invoices = [
  { id: 1, date: '2024-03-01', amount: 49.00, status: 'paid', plan: 'Professional' },
  { id: 2, date: '2024-02-01', amount: 49.00, status: 'paid', plan: 'Professional' },
  { id: 3, date: '2024-01-01', amount: 19.00, status: 'paid', plan: 'Starter' },
];

export default function Billing() {
  const [billingPeriod, setBillingPeriod] = useState('monthly');

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Billing</h1>
        <p className="text-gray-500 mt-1">Manage your subscription and billing</p>
      </div>

      <div className="flex items-center justify-center gap-4 mb-4">
        <span className={`text-sm ${billingPeriod === 'monthly' ? 'font-medium text-gray-900' : 'text-gray-500'}`}>Monthly</span>
        <button
          onClick={() => setBillingPeriod(billingPeriod === 'monthly' ? 'yearly' : 'monthly')}
          className={`relative w-12 h-6 rounded-full transition-colors ${billingPeriod === 'yearly' ? 'bg-indigo-600' : 'bg-gray-300'}`}
        >
          <div className={`absolute top-0.5 w-5 h-5 bg-white rounded-full shadow transition-transform ${billingPeriod === 'yearly' ? 'translate-x-6' : 'translate-x-0.5'}`} />
        </button>
        <span className={`text-sm ${billingPeriod === 'yearly' ? 'font-medium text-gray-900' : 'text-gray-500'}`}>
          Yearly <Badge variant="success">Save 20%</Badge>
        </span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {plans.map((plan) => (
          <Card key={plan.id} className={plan.popular ? 'ring-2 ring-indigo-600 relative' : ''}>
            {plan.popular && (
              <div className="absolute -top-3 left-1/2 -translate-x-1/2">
                <Badge variant="primary" className="flex items-center gap-1">
                  <Sparkles className="w-3 h-3" /> Most Popular
                </Badge>
              </div>
            )}
            <CardHeader>
              <CardTitle>{plan.name}</CardTitle>
              <p className="text-sm text-gray-500">{plan.description}</p>
            </CardHeader>
            <CardContent>
              <div className="mb-4">
                <span className="text-3xl font-bold text-gray-900">
                  ${billingPeriod === 'yearly' ? Math.round(plan.price * 0.8) : plan.price}
                </span>
                {plan.price > 0 && <span className="text-gray-500">/{plan.period}</span>}
              </div>
              <ul className="space-y-2 mb-6">
                {plan.features.map((feature) => (
                  <li key={feature} className="flex items-center gap-2 text-sm text-gray-600">
                    <Check className="w-4 h-4 text-green-500 flex-shrink-0" />
                    {feature}
                  </li>
                ))}
              </ul>
              <Button
                variant={plan.current ? 'secondary' : plan.popular ? 'primary' : 'secondary'}
                className="w-full"
                disabled={plan.current}
              >
                {plan.cta}
              </Button>
            </CardContent>
          </Card>
        ))}
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <FileText className="w-5 h-5" /> Invoices
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-gray-100">
                  <th className="text-left py-3 px-4 font-medium text-gray-500">Date</th>
                  <th className="text-left py-3 px-4 font-medium text-gray-500">Plan</th>
                  <th className="text-left py-3 px-4 font-medium text-gray-500">Amount</th>
                  <th className="text-left py-3 px-4 font-medium text-gray-500">Status</th>
                  <th className="text-right py-3 px-4 font-medium text-gray-500">Receipt</th>
                </tr>
              </thead>
              <tbody>
                {invoices.map((inv) => (
                  <tr key={inv.id} className="border-b border-gray-50 hover:bg-gray-50">
                    <td className="py-3 px-4">{inv.date}</td>
                    <td className="py-3 px-4">{inv.plan}</td>
                    <td className="py-3 px-4 font-medium">${inv.amount.toFixed(2)}</td>
                    <td className="py-3 px-4">
                      <Badge variant="success">{inv.status}</Badge>
                    </td>
                    <td className="py-3 px-4 text-right">
                      <button className="text-indigo-600 hover:text-indigo-700">
                        <ExternalLink className="w-4 h-4" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
