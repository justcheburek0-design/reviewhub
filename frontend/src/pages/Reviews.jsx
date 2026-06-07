import React, { useState } from 'react';
import { Search, Filter, Download, Upload, Plus, Trash2, MessageSquare, ChevronDown } from 'lucide-react';
import Card, { CardHeader, CardTitle, CardContent } from '../components/ui/Card';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';
import StarRating from '../components/ui/StarRating';
import Pagination from '../components/ui/Pagination';
import Spinner from '../components/ui/Spinner';
import EmptyState from '../components/ui/EmptyState';
import Modal from '../components/ui/Modal';
import Input from '../components/ui/Input';
import Textarea from '../components/ui/Textarea';
import Select from '../components/ui/Select';
import useReviewStore from '../stores/reviewStore';
import { formatDate, getSentimentLabel, truncate } from '../utils/helpers';

export default function Reviews() {
  const store = useReviewStore();
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showReplyModal, setShowReplyModal] = useState(false);
  const [selectedReview, setSelectedReview] = useState(null);
  const [replyContent, setReplyContent] = useState('');
  const [searchInput, setSearchInput] = useState('');
  const [showFilters, setShowFilters] = useState(false);

  const [newReview, setNewReview] = useState({
    author_name: '', author_email: '', rating: 5, title: '', content: '', source: 'manual',
  });

  const handleCreate = async () => {
    const result = await store.createReview(newReview);
    if (result.success) {
      setShowCreateModal(false);
      setNewReview({ author_name: '', author_email: '', rating: 5, title: '', content: '', source: 'manual' });
    }
  };

  const handleReply = async () => {
    if (selectedReview && replyContent) {
      await store.replyToReview(selectedReview.id, replyContent);
      setShowReplyModal(false);
      setReplyContent('');
    }
  };

  const handleDelete = async (id) => {
    if (confirm('Are you sure you want to delete this review?')) {
      await store.deleteReview(id);
    }
  };

  const handleExport = (format) => store.exportReviews(format);

  const statusOptions = [
    { value: '', label: 'All Statuses' },
    { value: 'published', label: 'Published' },
    { value: 'pending', label: 'Pending' },
    { value: 'hidden', label: 'Hidden' },
    { value: 'flagged', label: 'Flagged' },
  ];

  const ratingOptions = [
    { value: '', label: 'All Ratings' },
    { value: '5', label: '5 Stars' },
    { value: '4', label: '4 Stars' },
    { value: '3', label: '3 Stars' },
    { value: '2', label: '2 Stars' },
    { value: '1', label: '1 Star' },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Reviews</h1>
          <p className="text-gray-500 mt-1">{store.total} total reviews</p>
        </div>
        <div className="flex items-center gap-2">
          <Button variant="secondary" onClick={() => handleExport('csv')}>
            <Download className="w-4 h-4" /> Export
          </Button>
          <Button onClick={() => setShowCreateModal(true)}>
            <Plus className="w-4 h-4" /> Add Review
          </Button>
        </div>
      </div>

      <Card>
        <CardContent>
          <div className="flex items-center gap-3 mb-4">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
              <input
                type="text"
                value={searchInput}
                onChange={(e) => setSearchInput(e.target.value)}
                placeholder="Search reviews..."
                className="w-full pl-10 pr-4 py-2 border border-gray-200 rounded-lg text-sm focus:ring-2 focus:ring-indigo-500 outline-none"
                onKeyDown={(e) => e.key === 'Enter' && store.setFilters({ search: searchInput })}
              />
            </div>
            <Button variant="secondary" onClick={() => setShowFilters(!showFilters)}>
              <Filter className="w-4 h-4" /> Filters
            </Button>
          </div>

          {showFilters && (
            <div className="grid grid-cols-1 md:grid-cols-4 gap-3 mb-4 p-4 bg-gray-50 rounded-lg">
              <Select
                options={statusOptions}
                value={store.filters.status || ''}
                onChange={(e) => store.setFilters({ status: e.target.value || null })}
              />
              <Select
                options={ratingOptions}
                value={store.filters.rating || ''}
                onChange={(e) => store.setFilters({ rating: e.target.value ? parseInt(e.target.value) : null })}
              />
              <Select
                options={[
                  { value: '', label: 'All Sentiments' },
                  { value: 'positive', label: 'Positive' },
                  { value: 'neutral', label: 'Neutral' },
                  { value: 'negative', label: 'Negative' },
                ]}
                value={store.filters.sentiment || ''}
                onChange={(e) => store.setFilters({ sentiment: e.target.value || null })}
              />
              <Button variant="ghost" onClick={() => {
                store.setFilters({ rating: null, status: null, sentiment: null, source: null, search: '' });
                setSearchInput('');
              }}>
                Clear Filters
              </Button>
            </div>
          )}

          {store.isLoading ? (
            <Spinner size="lg" />
          ) : store.reviews.length === 0 ? (
            <EmptyState
              icon={MessageSquare}
              title="No reviews found"
              description="Start collecting reviews by adding them manually or embedding the widget."
              action={<Button onClick={() => setShowCreateModal(true)}>Add First Review</Button>}
            />
          ) : (
            <div className="space-y-3">
              {store.reviews.map((review) => (
                <div key={review.id} className="p-4 border border-gray-100 rounded-lg hover:border-gray-200 transition-colors">
                  <div className="flex items-start justify-between">
                    <div className="flex items-start gap-3 flex-1">
                      <div className="w-10 h-10 bg-indigo-100 rounded-full flex items-center justify-center flex-shrink-0">
                        <span className="text-sm font-medium text-indigo-600">
                          {(review.author_name || 'A').charAt(0).toUpperCase()}
                        </span>
                      </div>
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-2 flex-wrap">
                          <span className="font-medium text-gray-900">{review.author_name || 'Anonymous'}</span>
                          <StarRating rating={review.rating} size="sm" />
                          <Badge variant={
                            review.status === 'published' ? 'success' :
                            review.status === 'pending' ? 'warning' :
                            review.status === 'flagged' ? 'danger' : 'default'
                          }>
                            {review.status}
                          </Badge>
                          {review.sentiment && (
                            <Badge variant={
                              review.sentiment === 'positive' ? 'success' :
                              review.sentiment === 'negative' ? 'danger' : 'info'
                            }>
                              {getSentimentLabel(review.sentiment)}
                            </Badge>
                          )}
                        </div>
                        {review.title && <p className="text-sm font-medium text-gray-800 mt-1">{review.title}</p>}
                        <p className="text-sm text-gray-600 mt-1">{truncate(review.content, 200)}</p>
                        <div className="flex items-center gap-3 mt-2">
                          <span className="text-xs text-gray-400">{formatDate(review.created_at)}</span>
                          <span className="text-xs text-gray-400">via {review.source || 'widget'}</span>
                        </div>
                      </div>
                    </div>
                    <div className="flex items-center gap-1 ml-4">
                      <button
                        onClick={() => { setSelectedReview(review); setShowReplyModal(true); }}
                        className="p-2 rounded-lg hover:bg-gray-100 transition-colors"
                        title="Reply"
                      >
                        <MessageSquare className="w-4 h-4 text-gray-500" />
                      </button>
                      <button
                        onClick={() => handleDelete(review.id)}
                        className="p-2 rounded-lg hover:bg-red-50 transition-colors"
                        title="Delete"
                      >
                        <Trash2 className="w-4 h-4 text-red-500" />
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}

          <div className="mt-6">
            <Pagination
              page={store.page}
              pageSize={store.pageSize}
              total={store.total}
              onChange={store.setPage}
            />
          </div>
        </CardContent>
      </Card>

      <Modal isOpen={showCreateModal} onClose={() => setShowCreateModal(false)} title="Add Review" size="lg">
        <div className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <Input label="Author Name" value={newReview.author_name}
              onChange={(e) => setNewReview({ ...newReview, author_name: e.target.value })} />
            <Input label="Author Email" type="email" value={newReview.author_email}
              onChange={(e) => setNewReview({ ...newReview, author_email: e.target.value })} />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Rating</label>
            <StarRating rating={newReview.rating} size="lg" interactive
              onChange={(r) => setNewReview({ ...newReview, rating: r })} />
          </div>
          <Input label="Title" value={newReview.title}
            onChange={(e) => setNewReview({ ...newReview, title: e.target.value })} />
          <Textarea label="Review Content" value={newReview.content} rows={4}
            onChange={(e) => setNewReview({ ...newReview, content: e.target.value })} />
          <div className="flex justify-end gap-2">
            <Button variant="secondary" onClick={() => setShowCreateModal(false)}>Cancel</Button>
            <Button onClick={handleCreate}>Add Review</Button>
          </div>
        </div>
      </Modal>

      <Modal isOpen={showReplyModal} onClose={() => setShowReplyModal(false)} title="Reply to Review">
        <div className="space-y-4">
          {selectedReview && (
            <div className="p-3 bg-gray-50 rounded-lg">
              <p className="text-sm font-medium">{selectedReview.author_name || 'Anonymous'}</p>
              <p className="text-sm text-gray-600 mt-1">{truncate(selectedReview.content, 150)}</p>
            </div>
          )}
          <Textarea label="Your Reply" value={replyContent} rows={4}
            onChange={(e) => setReplyContent(e.target.value)}
            placeholder="Write your response..." />
          <div className="flex justify-end gap-2">
            <Button variant="secondary" onClick={() => setShowReplyModal(false)}>Cancel</Button>
            <Button onClick={handleReply}>Send Reply</Button>
          </div>
        </div>
      </Modal>
    </div>
  );
}
