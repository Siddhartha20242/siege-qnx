typedef struct _dispatch dispatch_t;
typedef struct { dispatch_t *dpp; int chid; int mntpt_id; int zero[2]; } name_attach_t;
#define DISPATCH_FLAG_NOLOCK 0x1
dispatch_t *dispatch_create_channel(int, unsigned);
name_attach_t *name_attach(dispatch_t *, const char *, unsigned);
int name_detach(name_attach_t *, unsigned);
int name_open(const char *, int);
int name_close(int);
