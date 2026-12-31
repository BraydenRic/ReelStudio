export interface AccountTotals {
  views: number;
  reach: number;
  likes: number;
  comments: number;
  shares: number;
  saved: number;
  like_rate: number | null;
  avg_watch_sec: number | null;
}

export interface AccountTikTok {
  enabled: boolean;
  handle?: string | null;
  status: "synced" | "behind" | "empty" | "ig_only";
  method: "tiktok_studio" | "buffer" | "none" | string;
  behind_count: number;
  synced_through: string | null;
  note: string;
  followers?: number | null;
  likes?: number | null;
  videos?: number | null;
}

export interface AccountYouTube {
  enabled: boolean;
  handle?: string | null;
  url?: string | null;
  subscribers?: number | null;
  videos?: number | null;
  views?: number | null;
  likes?: number | null;
}

export interface AccountData {
  id: string;
  name: string;
  handle: string;
  niche: string;
  accent: string;
  enabled: boolean;
  api: "facebook" | "instagram";
  post_times: string[];
  posts_per_day: number;
  followers: number | null;
  following: number | null;
  media_count: number | null;
  profile_picture_url: string | null;
  profile_error?: string | null;
  posted_count: number;
  ready_count: number;
  runway_days: number;
  autonomous_runway?: boolean;
  health: "healthy" | "warning" | "urgent" | "paused";
  next_slot: string | null;
  last_slot: string | null;
  tiktok?: AccountTikTok;
  youtube?: AccountYouTube;
  totals: AccountTotals;
  data_quality: {
    live_profile: boolean;
    live_insights_reels: number;
    live_basic_reels: number;
  };
}

export interface ReelMetric {
  id: string;
  account_id: string;
  account_name: string;
  handle: string;
  accent: string;
  folder: string;
  media_id: string;
  posted_at: string | null;
  permalink: string | null;
  caption: string;
  format: string;
  views: number | null;
  reach: number | null;
  likes: number | null;
  comments: number | null;
  shares: number | null;
  saved: number | null;
  avg_watch_sec: number | null;
  total_watch_min: number | null;
  like_rate: number | null;
  share_rate: number | null;
  save_rate: number | null;
  source: "live_insights" | "live_basic" | "snapshot" | "state_only";
  thumbnail_url?: string | null;
  cover_rel?: string | null;
}

export interface UpcomingItem {
  account_id: string;
  folder: string;
  scheduled_at: string;
  date_pt: string;
  time_pt: string;
  caption: string;
  format: string;
  has_video: boolean;
  cover_rel: string | null;
  tiktok_synced?: boolean | null;
}

export interface HistoryPoint {
  date: string;
  total_followers: number | null;
  total_views: number;
  total_reach: number;
  total_likes: number;
  total_shares: number;
  total_saved: number;
  total_posted: number;
}

export interface DashboardData {
  generated_at: string;
  generated_at_pt: string;
  live_accounts_synced: number;
  summary: {
    active_accounts: number;
    total_accounts: number;
    total_followers: number;
    tiktok_followers?: number;
    tiktok_likes?: number;
    youtube_subscribers?: number;
    youtube_views?: number;
    youtube_likes?: number;
    youtube_videos?: number;
    total_views: number;
    total_reach: number;
    total_likes: number;
    total_shares: number;
    total_saved: number;
    avg_like_rate: number | null;
    total_posted: number;
    total_queued: number;
    shortest_runway_days: number;
  };
  accounts: AccountData[];
  reels: ReelMetric[];
  upcoming: UpcomingItem[];
  history: HistoryPoint[];
}

export type ReviewStatus = "pending" | "approved" | "fix" | "rejected" | "queued" | "archived";

export interface ReviewDecision {
  status: ReviewStatus;
  note: string;
  updatedAt: string;
}

export interface StagingItem {
  id: string;
  group: string;
  name: string;
  era: string;
  desc: string;
  res: string;
  dur: number;
  file: string;
  decision: ReviewDecision;
}
