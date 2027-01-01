// Package collector implements the read-only GitHub REST transport and inventory.
package collector

import (
	"archive/zip"
	"bytes"
	"context"
	"fmt"
	"github.com/trungvt1108/RunWitness/internal/model"
	"io"
	"io/fs"
	"net/http"
	"net/url"
	"strconv"
	"strings"
	"sync"
	"time"
)

type client struct {
	http        *http.Client
	base, token string
	mu          sync.Mutex
	issues      []model.Issue
	requests    int
	budget      int
	exhausted   bool
}

func (c *client) issue(loc, kind string) {
	c.mu.Lock()
	defer c.mu.Unlock()
	c.issues = append(c.issues, model.Issue{Locator: loc, Kind: kind})
}
func allowRedirect(req *http.Request, via []*http.Request) error {
	req.Header.Del("Authorization")
	req.Header.Del("Referer")
	host := strings.ToLower(req.URL.Hostname())
	if len(via) > 3 || len(via) == 0 || !strings.HasSuffix(via[0].URL.Path, "/logs") || req.URL.Scheme != "https" || req.URL.Port() != "" || req.URL.User != nil || (!strings.HasSuffix(host, ".blob.core.windows.net") && !strings.HasSuffix(host, ".actions.githubusercontent.com") && !strings.HasSuffix(host, ".githubusercontent.com")) {
		return http.ErrUseLastResponse
	}
	return nil
}
func backoff(h http.Header, code, n int) time.Duration {
	wait := time.Duration(1<<n) * time.Second
	if x := h.Get("Retry-After"); x != "" {
		if secs, e := strconv.Atoi(x); e == nil && secs >= 0 && secs <= 30 {
			return time.Duration(secs) * time.Second
		}
		if t, e := http.ParseTime(x); e == nil {
			return max(0, time.Until(t))
		}
		return -1
	}
	if h.Get("X-RateLimit-Remaining") == "0" {
		reset, e := strconv.ParseInt(h.Get("X-RateLimit-Reset"), 10, 64)
		if e != nil {
			return -1
		}
		return max(wait, time.Until(time.Unix(reset, 0)))
	}
	if code == 403 || code == 429 {
		return -1
	}
	if code >= 500 || code == 0 {
		return wait
	}
	return -1
}
func (c *client) get(ctx context.Context, path, loc string, limit int64) ([]byte, string) {
	var attempts []model.Issue
	status := "network_error"
	defer func() {
		c.mu.Lock()
		defer c.mu.Unlock()
		for i := range attempts {
			attempts[i].Recovered = status == "ok"
		}
		c.issues = append(c.issues, attempts...)
	}()
	for n := 0; n < 3; n++ {
		if ctx.Err() != nil {
			status = "interrupted"
			break
		}
		req, err := http.NewRequestWithContext(ctx, "GET", c.base+path, nil)
		if err != nil {
			status = "invalid_locator"
			break
		}
		req.Header.Set("Accept", "application/vnd.github+json")
		req.Header.Set("X-GitHub-Api-Version", "2026-03-10")
		req.Header.Set("User-Agent", "RunWitness/"+model.Version)
		if c.token != "" {
			req.Header.Set("Authorization", "Bearer "+c.token)
		}
		c.mu.Lock()
		if c.budget > 0 && c.requests >= c.budget {
			c.exhausted = true
			c.mu.Unlock()
			status = "request_budget"
			attempts = append(attempts, model.Issue{Kind: status, Locator: loc})
			break
		}
		c.requests++
		c.mu.Unlock()
		res, err := c.http.Do(req)
		var headers http.Header
		code := 0
		status = "network_error"
		if err == nil {
			code = res.StatusCode
			headers = res.Header
			status = fmt.Sprintf("http_%d", code)
			if code == 200 {
				data, e := io.ReadAll(io.LimitReader(res.Body, limit+1))
				_ = res.Body.Close()
				switch {
				case e != nil:
					status = "partial_response"
					code = 0
				case int64(len(data)) > limit:
					status = "size_limit"
				case len(data) == 0:
					status = "empty_response"
				default:
					status = "ok"
					return data, status
				}
			} else {
				_ = res.Body.Close()
			}
		}
		attempts = append(attempts, model.Issue{Kind: status, Locator: loc})
		delay := backoff(headers, code, n)
		if delay < 0 || delay > 30*time.Second || n == 2 {
			break
		}
		select {
		case <-ctx.Done():
			status = "interrupted"
		case <-time.After(delay):
		}
	}
	if status == "interrupted" || status == "invalid_locator" {
		attempts = append(attempts, model.Issue{Kind: status, Locator: loc})
	}
	return nil, status
}
func archiveOK(data []byte, minJobs int) bool {
	z, e := zip.NewReader(bytes.NewReader(data), int64(len(data)))
	if e != nil || len(z.File) == 0 || len(z.File) > 5000 {
		return false
	}
	remaining := int64(64 << 20)
	seen := map[string]bool{}
	files := 0
	for _, entry := range z.File {
		name := strings.TrimSuffix(entry.Name, "/")
		if !fs.ValidPath(name) || strings.ContainsAny(name, "\\:") || seen[name] || entry.Mode()&fs.ModeSymlink != 0 {
			return false
		}
		seen[name] = true
		if entry.FileInfo().IsDir() {
			continue
		}
		if !entry.Mode().IsRegular() || entry.UncompressedSize64 > uint64(remaining) {
			return false
		}
		f, e := entry.Open()
		if e != nil {
			return false
		}
		n, e := io.Copy(io.Discard, io.LimitReader(f, remaining+1))
		ce := f.Close()
		remaining -= n
		if e != nil || ce != nil || remaining < 0 || n == 0 {
			return false
		}
		if !strings.Contains(name, "/") && strings.HasSuffix(name, ".txt") {
			files++
		}
	}
	return files >= max(1, minJobs)
}
func query(since, until string) string {
	if since == "" && until == "" {
		return ""
	}
	q := since + ".." + until
	if since == "" {
		q = "<=" + until
	}
	if until == "" {
		q = ">=" + since
	}
	return "&created=" + url.QueryEscape(q)
}
