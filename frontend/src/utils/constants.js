export const APP_NAME = 'ReviewHub';
export const APP_VERSION = '1.0.0';

export const REVIEW_STATUS = {
  PUBLISHED: 'published',
  PENDING: 'pending',
  HIDDEN: 'hidden',
  FLAGGED: 'flagged',
};

export const SENTIMENT = {
  POSITIVE: 'positive',
  NEGATIVE: 'negative',
  NEUTRAL: 'neutral',
};

export const REVIEW_SOURCE = {
  WIDGET: 'widget',
  EMAIL: 'email',
  IMPORT: 'import',
  API: 'api',
  MANUAL: 'manual',
};

export const USER_ROLE = {
  OWNER: 'owner',
  ADMIN: 'admin',
  MEMBER: 'member',
  VIEWER: 'viewer',
};

export const PLAN = {
  FREE: 'free',
  STARTER: 'starter',
  PROFESSIONAL: 'professional',
  ENTERPRISE: 'enterprise',
};

export const INTEGRATION_TYPE = {
  WEBHOOK: 'webhook',
  SLACK: 'slack',
  ZAPIER: 'zapier',
  SHOPIFY: 'shopify',
  WOOCOMMERCE: 'woocommerce',
  CUSTOM: 'custom',
};

export const PAGINATION = {
  DEFAULT_PAGE_SIZE: 20,
  PAGE_SIZE_OPTIONS: [10, 20, 50, 100],
};

export const DATE_FORMATS = {
  SHORT: { year: 'numeric', month: 'short', day: 'numeric' },
  LONG: { year: 'numeric', month: 'long', day: 'numeric', weekday: 'long' },
  TIME: { hour: '2-digit', minute: '2-digit' },
};
