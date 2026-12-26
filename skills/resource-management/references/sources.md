# Sources

The method comes from our own work, checked against these.

- Brendan Gregg, [The USE Method](https://www.brendangregg.com/usemethod.html). For every resource, check utilisation, saturation and errors.
- Brendan Gregg, [Linux Load Averages](https://www.brendangregg.com/blog/2017-08-08/linux-load-averages.html). Why the load figure includes work waiting on a disk.
- Marc Brooker, [Timeouts, retries, and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/). Retries are "selfish", retries at several layers multiply, and calls with side effects need a way to recognise a repeat.
- Google, [Handling Overload](https://sre.google/sre-book/handling-overload/), in Site Reliability Engineering. Ranking requests by how critical they are, and why counting requests is a poor measure of capacity.
- Anthropic, [Rate limits](https://platform.claude.com/docs/en/api/rate-limits). How one provider counts requests and tokens, and how a spending limit differs from a rate limit.
- Anthropic, [Manage costs effectively](https://code.claude.com/docs/en/costs). Finding what uses tokens in a coding agent.

Limits and prices change, so read your own provider's current page.
