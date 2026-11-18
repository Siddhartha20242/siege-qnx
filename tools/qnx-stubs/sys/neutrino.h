#include <stdint.h>
#include <stddef.h>
#include <time.h>
#include <sys/types.h>
#include <signal.h>
struct _msg_info { int nd; int srcnd; pid_t pid; int32_t tid; int32_t chid; int32_t scoid; int32_t coid; int16_t priority; int16_t flags; int32_t msglen; int32_t srcmsglen; int32_t dstmsglen; int16_t type; uint16_t reserved; };
struct _server_info { pid_t pid; int32_t chid; };
#define _NTO_TIMEOUT_SEND 0x1
#define _NTO_TIMEOUT_REPLY 0x2
#define _NTO_TIMEOUT_RECEIVE 0x4
#define _NTO_CHF_FIXED_PRIORITY 0x1
#define _NTO_CHF_UNBLOCK 0x2
#define _NTO_CHF_DISCONNECT 0x4
#define _NTO_TCTL_RUNMASK 1
int TimerTimeout(clockid_t, int, const struct sigevent *, const uint64_t *, uint64_t *);
int MsgReceive(int, void *, size_t, struct _msg_info *);
int MsgReply(int, int, const void *, size_t);
int MsgError(int, int);
int MsgSend(int, const void *, size_t, void *, size_t);
int ChannelCreate(unsigned);
int ConnectServerInfo(pid_t, int, struct _server_info *);
int TraceEvent(int, ...);
int ThreadCtl(int, void *);
