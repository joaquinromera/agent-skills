# #42 Retry transfers when the bank has a transient error

**Labels:** enhancement, payouts

Last week about 2% of payouts failed because the bank returned 503 for a few
minutes, or our request timed out. Ops had to resubmit them by hand.

When the bank has a temporary problem we should try again a few times before
marking the transfer as failed. Rejections (bad account, insufficient funds,
anything 4xx except throttling) must keep failing immediately.

## Acceptance criteria

- [ ] A transfer that hits a timeout, 429, 502, 503 or 504 is retried.
- [ ] At most 3 attempts in total by default, configurable per environment.
- [ ] Waits grow between attempts so we don't hammer the bank while it recovers.
- [ ] Rejections (other 4xx) are not retried.
- [ ] We can see how many attempts a transfer took.
