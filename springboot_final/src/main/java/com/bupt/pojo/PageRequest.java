package com.bupt.pojo;

public class PageRequest {
    private int page = 1;
    private int pageSize = 10;

    // getter 和 setter
    public int getPage() {
        return page;
    }
    public void setPage(int page) {
        this.page = page;
    }
    public int getPageSize() {
        return pageSize;
    }
    public void setPageSize(int pageSize) {
        this.pageSize = pageSize;
    }
}